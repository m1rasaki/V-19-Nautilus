using UnityEngine;
using System.Collections.Generic;
internal static class Finish {
 static Texture2D paint,mask,detail;
 static Texture2D Load(string key,bool linear){
  var texture=new Texture2D(2,2,TextureFormat.RGBA32,false,linear);
  using(var stream=typeof(Finish).Assembly.GetManifestResourceStream("V19."+key))
  using(var bytes=new System.IO.MemoryStream()){
   stream.CopyTo(bytes);if(!texture.LoadImage(bytes.ToArray(),true))throw new System.IO.IOException(key);
  }
  texture.name="V19 "+key;texture.wrapMode=TextureWrapMode.Clamp;
  texture.filterMode=FilterMode.Bilinear;return texture;
 }
 public static void Apply(GameObject root){
  if(!paint){paint=Load("Coat",false);mask=Load("Mask",true);detail=Load("Micro",true);}
  var seen=new HashSet<Material>();int panels=0;
  foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true)){
   if(!r.name.StartsWith("V19_")||!r.sharedMaterial)continue;
   var m=r.sharedMaterial;
   if(r.name=="V19_Skin"){
    var mesh=r.GetComponent<MeshFilter>().sharedMesh;
    if(mesh&&mesh.isReadable){mesh.RecalculateTangents();panels++;}
   }
   if(!seen.Add(m)||!m.name.StartsWith("Finish_"))continue;
   var key=m.name.Substring(7).Split(' ')[0];
   void Surface(float metal,float sheen){m.SetFloat("_Metallic",metal);m.SetFloat("_Smoothness",sheen);}
   switch(key){
    case "Shell":
     m.SetTexture("_BaseMap",paint);m.SetTexture("_MetallicGlossMap",mask);m.SetTexture("_BumpMap",detail);
     m.EnableKeyword("_NORMALMAP");m.EnableKeyword("_METALLICSPECGLOSSMAP");
     Surface(.10f,1f);m.SetFloat("_BumpScale",.78f);break;
    case "Gasket":Surface(.04f,.20f);break;
    case "Fold":Surface(.24f,.35f);break;
    case "Plating":Surface(.115f,.374f);break;
    case "Sill":Surface(.52f,.43f);break;
    case "Rubber":case "Pad":Surface(.01f,.155f);break;
    case "Recess":case "Throat":Surface(.23f,.205f);break;
    case "Cuff":case "Frame":Surface(.19f,.34f);break;
    case "Blade":Surface(.73f,.43f);break;
    case "Petal":Surface(.79f,.395f);break;
    case "Steel":Surface(.66f,.53f);break;
    case "Rim":Surface(.54f,.46f);break;
    case "Inconel":Surface(.71f,.32f);break;
    case "Chrome":Surface(.84f,.68f);break;
    case "FrameAlloy":Surface(.43f,.32f);break;
   }
  }
  Debug.Log($"V19 coat panels={panels} finishes={seen.Count}");
 }
}
