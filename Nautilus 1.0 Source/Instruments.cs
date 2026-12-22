using System.Linq;
using System;
using UnityEngine.UI;
using UnityEngine;
using HarmonyLib;

// The VTOL's own TacScreen owns the render target, units, theme, camera
// switching, boot sequence and day/night emission. Only the panel UVs differ.
internal static class Instruments {
 internal static void Bind(GameObject stock,System.Collections.Generic.Dictionary<string,Renderer> deck){
  var display=stock.GetComponentsInChildren<MeshRenderer>(true).First(r=>r.name=="tacscreen"&&r.sharedMaterial);
  foreach(string key in new[]{"Display","Status","Standby","Readout"}){
   var panel=deck[key];
   panel.sharedMaterial=display.sharedMaterial;
   panel.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
  }
 }
 static Sprite profile;
 static Sprite Profile(){
  if(profile)return profile;
  var tex=new Texture2D(2,2,TextureFormat.RGBA32,false){name="V19 elevation",wrapMode=TextureWrapMode.Clamp};
  using(var s=typeof(Instruments).Assembly.GetManifestResourceStream("V19.Elevation"))
  using(var f=new System.IO.BinaryReader(s)){
   if(!tex.LoadImage(f.ReadBytes((int)s.Length),true))throw new System.IO.InvalidDataException("V19 elevation");
  }
  profile=Sprite.Create(tex,new Rect(0,0,tex.width,tex.height),new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect);
  return profile;
 }
 // Native PylonIndicator.Start computes the theme saturation, subscribes to
 // firing and rearm events and reads actual ammo. Replace only its artwork
 // and image references, before the game registers those listeners.
 public static bool Fit(PylonIndicator gauge,Aircraft a,Array sets){
  if(gauge.name!="frontProfile"||!gauge.GetComponentInParent<TacScreen>()||!gauge.TryGetComponent<Image>(out var face))return false;
  var type=sets.GetType().GetElementType();
  var images=AccessTools.Field(type,"pylonImages");
  var texts=AccessTools.Field(type,"pylonTexts");
  var anchors=new System.Collections.Generic.Dictionary<int,Vector2>();
  float[] stationX={3.2f,4.74f,6.52f};
  int group=0;
  foreach(var rack in a.weaponManager.hardpointSets){
   int side=1;
   foreach(var hardpoint in rack.hardpoints){
    int id=hardpoint.HardpointIndex;
    if(id<0||id>=sets.Length||anchors.ContainsKey(id))return false;
    anchors[id]=group==3?new Vector2(0,37):new Vector2(side*stationX[group]*20.5f,group==2?-26:-32);
    side=-side;
   }
   group++;
  }
  foreach(var child in face.GetComponentsInChildren<Graphic>(true))if(child!=face)child.enabled=false;
  face.sprite=Profile();face.preserveAspect=true;
  for(int i=0;i<sets.Length;i++){
   var slot=Activator.CreateInstance(type,true);
   var widgets=Array.Empty<Image>();
   if(anchors.TryGetValue(i,out var xy)){
    var go=new GameObject("V19_Store"+i,typeof(RectTransform),typeof(CanvasRenderer),typeof(Image)){layer=gauge.gameObject.layer};
    var img=go.GetComponent<Image>();img.raycastTarget=false;img.color=Color.green;
    var t=img.rectTransform;t.SetParent(face.transform,false);
    t.anchorMin=t.anchorMax=new Vector2(.5f,.5f);t.anchoredPosition=xy;t.sizeDelta=new Vector2(13,13);
    widgets=new[]{img};
   }
   images.SetValue(slot,widgets);texts.SetValue(slot,Array.CreateInstance(texts.FieldType.GetElementType(),0));sets.SetValue(slot,i);
  }
  Debug.Log("V19 profile "+string.Join(" ",anchors.Select(p=>p.Key+"="+p.Value)));
  return true;
 }
 [HarmonyPatch(typeof(TacScreen),"Initialize")]
 static class Monitor {
  static void Postfix(Aircraft aircraft,Material ___screenMaterial,Camera ___cam){
   if(!aircraft||!aircraft.definition||aircraft.definition.jsonKey!="v19_nautilus")return;
   int n=V19Gear.Panels(aircraft).Count(r=>r&&r.name=="V19_Deck"&&r.sharedMaterial==___screenMaterial);
   Debug.Log($"V19 native displays={n} feed={___cam?.targetTexture?.name} direct={(___screenMaterial&&___cam&&___screenMaterial.GetTexture("_EmissionMap")==___cam.targetTexture)}");
  }
 }
}
