using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using HarmonyLib;
using UnityEngine;
using UnityEngine.UI;

[HarmonyPatch(typeof(StatusDisplay),"Initialize")]
internal static class NautilusZones {
 static readonly Dictionary<string,Sprite> graphics=new Dictionary<string,Sprite>();
 static Texture2D atlas;
 static void Load(){
  if(atlas)return;
  var assembly=typeof(NautilusZones).Assembly;
  using(var bytes=new MemoryStream())
  using(var stream=assembly.GetManifestResourceStream("Nautilus.Zones")){
   stream.CopyTo(bytes);
   atlas=new Texture2D(2,2,TextureFormat.RGBA32,false);
   if(!atlas.LoadImage(bytes.ToArray(),true))throw new IOException("No V19 atlas");
  }
  atlas.wrapMode=TextureWrapMode.Clamp;
  using(var reader=new StreamReader(assembly.GetManifestResourceStream("Nautilus.Names"))){
   var labels=reader.ReadToEnd().Trim().Split(',').Concat(new[]{"background"}).ToArray();
   for(int i=0;i<labels.Length;i++){
    var image=Sprite.Create(atlas,new Rect(i%7*256,(3-i/7)*256,256,256),new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect);
    image.name="V19 "+labels[i];graphics[labels[i]]=image;
   }
  }
 }
 static void Prefix(Aircraft aircraft,List<PartStatusDisplay> ___statusDisplays,Image ___aircraftBackground){
  if(!aircraft||!aircraft.definition||aircraft.definition.jsonKey!="v19_nautilus")return;
  Load();___aircraftBackground.sprite=graphics["background"];
  int matched=0;
  foreach(var row in ___statusDisplays){
   var im=row.partImage;
   if(im.name=="VTOLTrainer1")im.name=aircraft.gameObject.name;
   string id=im.name==aircraft.name?"Nautilus":im.name;
   if(!graphics.TryGetValue(id,out var sprite))continue;
   im.sprite=sprite;var t=im.rectTransform;
   t.anchorMin=t.anchorMax=t.pivot=new Vector2(.5f,.5f);
   t.sizeDelta=___aircraftBackground.rectTransform.rect.size;t.anchoredPosition=Vector2.zero;
   t.localRotation=Quaternion.identity;t.localScale=Vector3.one;
   if(aircraft.partLookup.Any(x=>x&&x.name==im.name))matched++;
  }
  Debug.Log($"V19 damage links {matched}/{___statusDisplays.Count}");
 }
}
