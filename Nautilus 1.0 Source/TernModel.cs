using System;
using System.IO;
using UnityEngine;
using System.Collections.Generic;

public sealed class TernModel {
 sealed class Piece { public Mesh mesh; public Material paint; public int joint; }
 static List<Piece> pieces;
 readonly Transform[] bones=new Transform[9];
 static void Read(){
  var data=new List<Piece>();
  var palette=new Dictionary<(Color32,bool),Material>();
  using(var b=new BinaryReader(typeof(TernModel).Assembly.GetManifestResourceStream("V19.Tern"))){
   int groups=b.ReadInt32();
   var atlas=new Texture2D(2,2,TextureFormat.RGBA32,true,false){name="Tern enamel",anisoLevel=8,hideFlags=HideFlags.HideAndDontSave};
   if(!atlas.LoadImage(b.ReadBytes(b.ReadInt32()),true))throw new InvalidDataException("Tern enamel");
   for(int i=0;i<groups;i++){
    int j=b.ReadInt32();
    var color=new Color32(b.ReadByte(),b.ReadByte(),b.ReadByte(),255);
    float metal=b.ReadSingle(),gloss=b.ReadSingle();
    bool textured=b.ReadBoolean();
    bool lens=textured&&gloss>.8f;
    if(!palette.TryGetValue((color,lens),out var mat)){
     mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));
     mat.SetColor("_BaseColor",color);mat.SetFloat("_Metallic",metal);mat.SetFloat("_Smoothness",gloss);
     mat.SetFloat("_Cull",0);mat.hideFlags=HideFlags.HideAndDontSave;if(textured)mat.SetTexture("_BaseMap",atlas);
     if(lens){
      mat.EnableKeyword("_EMISSION");mat.SetTexture("_EmissionMap",atlas);
      mat.SetColor("_EmissionColor",new Color(.38f,.38f,.38f));
     }
     palette[(color,lens)]=mat;
    }
    int nv=b.ReadInt32(),nt=b.ReadInt32();
    var vertices=new Vector3[nv];var normals=new Vector3[nv];var triangles=new int[nt];var uv=new Vector2[nv];
    Vector3 V()=>new Vector3(b.ReadSingle(),b.ReadSingle(),b.ReadSingle());
    for(int k=0;k<nv;k++){vertices[k]=V();normals[k]=V();uv[k]=new Vector2(b.ReadSingle(),b.ReadSingle());}
    for(int k=0;k<nt;k++)triangles[k]=b.ReadInt32();
    var m=new Mesh{name="Tern "+j,hideFlags=HideFlags.HideAndDontSave};
    m.vertices=vertices;m.normals=normals;m.uv=uv;m.triangles=triangles;m.RecalculateBounds();
    data.Add(new Piece{mesh=m,paint=mat,joint=j});
   }
  }
  pieces=data;
 }
 public TernModel(Transform root){
  if(pieces==null||!pieces[0].mesh)Read();
  bones[0]=root;
  lift=new TernJets(root);
  for(int i=1;i<bones.Length;i++){
   string[] names={"Fuselage","Port root","Starboard root","Port fin","Starboard fin","Impeller","Rotary","Port tip","Starboard tip"};
   var t=bones[i]=new GameObject(names[i]).transform;
   t.SetParent(i>6?bones[i-6]:root,false);
   float d=i%2==1?-1:1;
   t.localPosition=i>6?new Vector3(d*.208f,.086f,0):
     i==6?new Vector3(-.094f,-.048f,.305f):
     i<3?new Vector3(d*.156f,.016f,-.009f):
     i<5?new Vector3(d*.088f,.014f,-.187f):new Vector3(0,.023f,-.323f);
  }
  foreach(var p in pieces){
   var g=new GameObject(p.mesh.name);g.transform.SetParent(bones[p.joint],false);
   g.AddComponent<MeshFilter>().sharedMesh=p.mesh;g.AddComponent<MeshRenderer>().sharedMaterial=p.paint;
  }
 }
 // The native unit owns damage, detachment, fuel loss and disabled state.
 // The visual is shared with the berth, so ignore callbacks after capture.
 readonly HashSet<int> missing=new HashSet<int>();
 public void PaintDamage(int joint,float damage,bool detached){
  if(joint==1||joint==2)PaintDamage(joint+6,damage,detached);
  if(detached&&joint!=0)missing.Add(joint);
  var block=new MaterialPropertyBlock();
  for(int i=0;i<bones[joint].childCount;i++){
   var r=bones[joint].GetChild(i).GetComponent<MeshRenderer>();if(!r)continue;
   if(missing.Contains(joint)){r.enabled=false;continue;}
   var col=r.sharedMaterial.GetColor("_BaseColor");
   block.SetColor("_BaseColor",Color.Lerp(col,new Color(.052f,.046f,.043f),damage*.86f));
   block.SetFloat("_Smoothness",.13f);r.SetPropertyBlock(block);
  }
 }
 public void Restore(){
  missing.Clear();
  foreach(var r in bones[0].GetComponentsInChildren<MeshRenderer>(true)){r.enabled=true;r.SetPropertyBlock(null);}
 }
 readonly TernJets lift;
 public void Power(Vector3 local)=>lift.Set(local);
 public Transform Barrel=>bones[6];
 public void Fan(){bones[5].Rotate(0,0,Time.deltaTime*1250);}
 public void Fold(float f){
  for(int i=0;i<2;i++){
   float d=i==0?-1:1;
   float t=1-f;
   bones[i+1].localPosition=new Vector3(d*(.156f+.015f*t),.016f+.006f*t,-.009f+.246f*t);
   bones[i+1].localRotation=Quaternion.Euler(73*t,d*90*t,-d*22.46f*t);
   bones[i+7].localRotation=Quaternion.Euler(0,0,d*29*t);
   bones[i+3].localPosition=new Vector3(d*(.088f+.014f*t),.014f,-.187f);
   bones[i+3].localRotation=Quaternion.Euler(-55*t,0,-d*(28-23*t));
  }
 }
}




// Four recessed vectoring outlets clear the saddle and the folded tips.
sealed class TernJets {
 static Mesh rim,cone;
 static Material titanium,plume;
 readonly Transform[] jets=new Transform[4],cups=new Transform[4];
 static Mesh Lathe(params Vector2[] rows){
  const int n=20;
  var v=new Vector3[n*rows.Length];var ix=new int[(rows.Length-1)*n*6];
  var c=new Color[v.Length];
  for(int j=0;j<rows.Length;j++)for(int k=0;k<n;k++){
   int l=j*n+k,r=j*n+(k+1)%n;
   float a=Mathf.PI*2*k/n;
   v[l]=new Vector3(rows[j].x*Mathf.Cos(a),rows[j].y,rows[j].x*Mathf.Sin(a));
   c[l]=new Color(.49f,.82f,1,Mathf.Pow(1f-j/(float)(rows.Length-1),2)*.72f);
   if(j==rows.Length-1)continue;
   int t=6*l;ix[t]=l;ix[t+1]=r;ix[t+2]=l+n;ix[t+3]=r;ix[t+4]=r+n;ix[t+5]=l+n;
  }
  var mesh=new Mesh{hideFlags=HideFlags.HideAndDontSave,vertices=v,colors=c,triangles=ix};
  mesh.RecalculateNormals();mesh.RecalculateBounds();return mesh;
 }
 static Transform Piece(Transform parent,Mesh mesh,Material mat,string name){
  var g=new GameObject(name);g.transform.SetParent(parent,false);
  g.AddComponent<MeshFilter>().sharedMesh=mesh;
  var r=g.AddComponent<MeshRenderer>();r.sharedMaterial=mat;
  r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
  return g.transform;
 }
 public TernJets(Transform root){
  if(!rim){
   rim=Lathe(new Vector2(.032f,.028f),new Vector2(.029f,-.004f),new Vector2(.026f,-.008f),new Vector2(.021f,-.009f),new Vector2(.016f,.006f),new Vector2(0,.008f));
   cone=Lathe(new Vector2(.019f,0),new Vector2(.014f,-.032f),new Vector2(.022f,-.11f),new Vector2(.037f,-.22f));
   titanium=new Material(Shader.Find("Universal Render Pipeline/Lit")){hideFlags=HideFlags.HideAndDontSave};
   titanium.SetColor("_BaseColor",new Color32(61,68,76,255));titanium.SetFloat("_Metallic",.69f);titanium.SetFloat("_Smoothness",.64f);titanium.SetFloat("_Cull",0);
   plume=new Material(Shader.Find("Universal Render Pipeline/Particles/Unlit")??Shader.Find("Universal Render Pipeline/Unlit")){hideFlags=HideFlags.HideAndDontSave};
   plume.SetFloat("_Surface",1);plume.SetFloat("_Blend",2);plume.SetFloat("_SrcBlend",5);plume.SetFloat("_DstBlend",1);
   plume.SetFloat("_ZWrite",0);plume.SetFloat("_Cull",0);plume.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
   plume.SetColor("_BaseColor",new Color(.6f,.85f,1,.6f));plume.renderQueue=3002;
  }
  for(int i=0;i<4;i++){
   var t=cups[i]=Piece(root,rim,titanium,"Lift vector");
   t.localPosition=new Vector3(i%2==0?-.068f:.068f,i<2?-.087f:-.067f,i<2?.129f:-.132f);
   jets[i]=Piece(t,cone,plume,"Lift wash");jets[i].localPosition=Vector3.down*.008f;
  }
  Set(Vector3.zero);
 }
 public void Set(Vector3 force){
  float power=Mathf.Clamp01(force.magnitude/19.6f);
  var dir=Vector3.RotateTowards(Vector3.up,force.normalized,1.32f,1);
  for(int i=0;i<4;i++){
   cups[i].localRotation=power>.025f?Quaternion.FromToRotation(Vector3.up,dir):Quaternion.identity;
   var t=jets[i]; t.gameObject.SetActive(power>.025f);
   t.localScale=new Vector3(1,power*(.94f+.06f*Mathf.Sin(63*Time.time+i)),1);
  }
 }
}
