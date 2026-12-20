using System.Collections.Generic;
using UnityEngine;
using System.IO;

// Only the new deck uses these materials. Do not recolour the exterior
// batches that share a finish name or the game's own display material.
internal static class DeckFinish {
 static Texture2D Load(string key,bool linear){
  var tex=new Texture2D(2,2,TextureFormat.RGBA32,true,linear){name="V19 "+key,anisoLevel=4,filterMode=FilterMode.Trilinear};
  using(var s=typeof(DeckFinish).Assembly.GetManifestResourceStream("V19."+key))
  using(var f=new BinaryReader(s))
   if(!tex.LoadImage(f.ReadBytes((int)s.Length),true))throw new InvalidDataException(key);
  return tex;
 }
 public static void Apply(Dictionary<string,Renderer> deck){
  var coat=Load("Enamel",false);var grain=Load("Peen",true);
  void Paint(string key,byte r,byte g,byte b,float metal,float sheen,float relief){
   var src=deck[key].sharedMaterial;
   var m=new Material(src){name=src.name+" Cockpit"};
   m.SetColor("_BaseColor",new Color32(r,g,b,255));
   m.SetFloat("_Smoothness",sheen);m.SetFloat("_Metallic",metal);
   m.SetTexture("_BaseMap",coat);m.SetTexture("_BumpMap",grain);
   m.EnableKeyword("_NORMALMAP");m.SetFloat("_BumpScale",relief);
   deck[key].sharedMaterial=m;
  }
  Paint("Trim",88,83,80,.18f,.32f,.94f);
  Paint("Rim",172,164,157,.39f,.37f,.77f);
  Paint("Steel",167,161,155,.59f,.48f,.42f);
  Paint("Frame",126,121,116,.40f,.35f,.91f);
  Paint("Cuff",171,164,157,.26f,.31f,.88f);
  Paint("Pad",58,56,51,.015f,.18f,.64f);
  Paint("Rubber",37,33,32,.005f,.22f,.56f);
  void Tint(string key,byte r,byte g,byte b,float metal,float sheen){
   var src=deck[key].sharedMaterial;
   var m=new Material(src){name=src.name+" Cockpit"};
   m.SetColor("_BaseColor",new Color32(r,g,b,255));
   m.SetFloat("_Smoothness",sheen);m.SetFloat("_Metallic",metal);
   deck[key].sharedMaterial=m;
  }
  Tint("Chrome",157,149,141,.63f,.39f);
  Tint("Ivory",164,158,150,.16f,.34f);
  Tint("Rescue",199,44,30,.26f,.37f);
  Tint("Band",192,139,50,.35f,.38f);
 }
}
