using System;
using System.Linq;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using Blueprinter;
using Object=UnityEngine.Object;

public static class NautilusBuild {
 const string root="Assets/Blueprinter/Mods/Nautilus/";
 const string game="Assets/Blueprinter/_donotship/";
 const string key="v19_nautilus";
 static GameObject craft;

 static List<Renderer> exterior=new List<Renderer>();
 static T Save<T>(T o,string n) where T:Object {
  o.name=n; AssetDatabase.CreateAsset(o,root+n+(o is Material?".mat":".asset")); return o;
 }
 static void Set(Object o,string k,object v){
  var so=new SerializedObject(o);var p=so.FindProperty(k);
  if(p==null)throw new Exception("Missing "+k);
  if(v is string s)p.stringValue=s;
  else if(v is int i)p.intValue=i;
  else if(v is float f)p.floatValue=f;
  else if(v is Color color)p.colorValue=color;
  else if(v is Vector3 pos)p.vector3Value=pos;
  else if(v is bool b)p.boolValue=b;
  else p.objectReferenceValue=(Object)v;
  so.ApplyModifiedPropertiesWithoutUndo();EditorUtility.SetDirty(o);
 }
 static Texture2D Plate(string path,bool normal,bool linear){
  var tex=new Texture2D(2,2,TextureFormat.RGBA32,true,linear);
  if(!tex.LoadImage(File.ReadAllBytes(path+".png")))throw new IOException(path);
  if(normal){
   var px=tex.GetPixels32();
   for(int i=0;i<px.Length;i++){px[i].a=px[i].r;px[i].r=255;}
   tex.SetPixels32(px);
  }
  tex.anisoLevel=8;tex.filterMode=FilterMode.Trilinear;tex.wrapMode=TextureWrapMode.Clamp;
  tex.Apply();tex.Compress(true);return Save(tex,path);
 }
 static Dictionary<string,Material> finishes=new Dictionary<string,Material>();
 static Material Finish(string key){
  if(finishes.TryGetValue(key,out var cached))return cached;
  var m=new Material(Shader.Find("Universal Render Pipeline/Lit"));m.SetFloat("_Cull",0);
  string[] palette={"Plating637989","Fold485d6f","Gasket192631","Sill73828d","Trim293238","Pad373d39","Harness787360","Frame344d5d","Rubber13202b","Steel56636d","Cuff324453","Recess0d151d","Blade788790","Throat212b35","Inconel545755","Petal656a6e","Bandb8914c","Keel223848","Ivoryadb9b5","Chrome94a7ad","FrameAlloy7d8f8b","Cableb76938","Ceramic8095a2","Rim536672","Rescueeb4e31"};
  bool metal="Steel Blade Petal Chrome Inconel FrameAlloy".Split(' ').Contains(key);
  m.SetFloat("_Metallic",metal?.68f:.13f);m.SetFloat("_Smoothness",metal?.52f:.32f);
  foreach(var v in palette)if(v.Substring(0,v.Length-6)==key&&ColorUtility.TryParseHtmlString("#"+v.Substring(v.Length-6),out var color))m.SetColor("_BaseColor",color);
  if(key=="Shell"||key=="Display"||key=="Standby"||key=="Status"||key=="Readout"||key.StartsWith("Deck")||key.StartsWith("Console")||key.StartsWith("Keys")){
   var path=key=="Shell"?"Factory":key;var tex=new Texture2D(2,2,TextureFormat.RGBA32,false);
   tex.LoadImage(File.ReadAllBytes(path+".png"));tex.wrapMode=TextureWrapMode.Clamp;
   tex.Apply(false,true);m.SetTexture("_BaseMap",Save(tex,"Paint_"+key));
  }
  if(key=="Visor"){
   m.SetFloat("_Surface",1);m.SetFloat("_ZWrite",0);m.SetFloat("_SrcBlend",5);m.SetFloat("_DstBlend",10);
   m.SetColor("_BaseColor",new Color(.502f,.612f,.608f,.165f));m.SetFloat("_Smoothness",.95f);
   m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");m.SetOverrideTag("RenderType","Transparent");m.renderQueue=3000;
   m.SetShaderPassEnabled("ShadowCaster",false);
  }
  return finishes[key]=Save(m,"Finish_"+key);
 }
 static Vector3 Read3(BinaryReader r)=>new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
 static void Exterior(){
  var nodes=craft.GetComponentsInChildren<Transform>(true);
  foreach(var t in nodes){
   int side=t.name.Contains("L")?-1:1;
   if(t.name=="pylon1L_mountPoint"||t.name=="pylon1R_mountPoint")t.position=craft.transform.TransformPoint(3.195f*side,-.036f,-.50f);
   if(t.name=="pylon2L_mountPoint"||t.name=="pylon2R_mountPoint")t.position=craft.transform.TransformPoint(4.74f*side,.08f,-.8f);
   if(t.name=="pylon_wingtip_L"||t.name=="pylon_wingtip_R")t.position=craft.transform.TransformPoint(6.515f*side,.31f,-1.34f);
   if(t.name=="pylonMount_fuselage_L"||t.name=="pylonMount_fuselage_R")t.position=craft.transform.TransformPoint(2.491f*side,-.191f,-.397f);
   if(t.name=="pylonMount_center")t.position=craft.transform.TransformPoint(0,-1.365f,.52f);
  }
  var pack=new GameObject("V19 RAM-45 cassette");
  using(var r=new BinaryReader(File.OpenRead("Nautilus.meshdata"))){
   int count=r.ReadInt32();
   for(int i=0;i<count;i++){
    int l=r.ReadInt32(),n=r.ReadInt32(),faces=r.ReadInt32();var pivot=Read3(r);
    var f=System.Text.Encoding.UTF8.GetString(r.ReadBytes(l)).Split('|');
    var parent=f[0]==""?craft.transform:nodes.First(t=>t.name==f[0]);
    var go=new GameObject("V19_"+f[1]);bool pod=f[1]=="Pack"||f[1]=="Bed"||f[1].StartsWith("Lid");
    go.transform.SetParent(pod?pack.transform:craft.transform,false);
    go.transform.localPosition=pod?pivot-new Vector3(0,1.05f,-2.895f):pivot;
    var v=new Vector3[n];var normals=new Vector3[n];var uv=new Vector2[n];var tris=new int[3*faces];
    for(int j=0;j<n;j++){v[j]=Read3(r)-pivot;normals[j]=Read3(r);uv[j]=new Vector2(r.ReadSingle(),r.ReadSingle());}
    for(int j=0;j<tris.Length;j++)tris[j]=r.ReadInt32();
    var mesh=new Mesh();if(n>65534)mesh.indexFormat=UnityEngine.Rendering.IndexFormat.UInt32;
    mesh.vertices=v;mesh.normals=normals;mesh.uv=uv;mesh.triangles=tris;mesh.RecalculateBounds();
    if(!pod)go.transform.SetParent(parent,true);
    go.AddComponent<MeshFilter>().sharedMesh=Save(mesh,"Hull_"+i.ToString("D3")+"_"+f[1]);
    var mr=go.AddComponent<MeshRenderer>();mr.sharedMaterial=Finish(f[2]);
    if(f[2]=="Visor")mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
    if(!pod)exterior.Add(mr);
    if(f[1]=="Frame"||f[1]=="Well"||f[1]=="Deck"){
     var lod=go.AddComponent<LODGroup>();lod.SetLODs(new[]{new LOD(.008f,new Renderer[]{mr})});lod.RecalculateBounds();
    }
   }
  }
  var components=craft.GetComponentsInChildren<MonoBehaviour>(true).Where(x=>x).ToArray();
  var radar=components.First(o=>o.GetType().Name=="Radar");
  var scan=new GameObject("V19 scan center").transform;scan.SetParent(craft.transform,false);scan.localPosition=new Vector3(0,1.694f,-.839f);
  Set(radar,"scanner",scan);Set(radar,"shared",true);Set(radar,"radarCone",0f);
  var info=AssetDatabase.LoadMainAssetAtPath(game+"MonoBehaviour/info_SAM_Radar1_PLACEHOLDER.asset");
  var missile=AssetDatabase.LoadMainAssetAtPath(game+"MonoBehaviour/SAM_Radar1_PLACEHOLDER.asset");
  var asm=radar.GetType().Assembly;
  var launcher=pack.AddComponent(asm.GetType("MissileLauncher",true));
  Set(launcher,"info",info);Set(launcher,"missile",missile);Set(launcher,"ammo",6);Set(launcher,"fireInterval",0f);Set(launcher,"reloadTime",30f);
  Set(launcher,"ejectionVelocity",new Vector3(0,0,20));
  var ls=new SerializedObject(launcher);var cells=ls.FindProperty("launchTransforms");cells.arraySize=6;
  for(int i=0;i<6;i++){
   var c=new GameObject("V19_Cell"+i).transform;c.SetParent(pack.transform,false);
   c.localPosition=new Vector3((i%2==0?-.243f:.243f),1.21f,(i/2-1)*.529f);c.localRotation=Quaternion.Euler(-90,0,0);
   cells.GetArrayElementAtIndex(i).objectReferenceValue=c;
  }
  ls.ApplyModifiedPropertiesWithoutUndo();
  var pf=PrefabUtility.SaveAsPrefabAsset(pack,root+"NautilusCassette.prefab");Object.DestroyImmediate(pack);
  var mount=Save(ScriptableObject.CreateInstance(asm.GetType("WeaponMount",true)),"V19Picket");
  Set(mount,"jsonKey","v19_ram45_compact6");Set(mount,"mountName","RAM-45 Compact x6");Set(mount,"ammo",6);Set(mount,"info",info);Set(mount,"prefab",pf);
  Set(mount,"description","Optional dorsal six-cell compact RAM-45 bay. Requires radar illumination.");Set(mount,"emptyMass",205f);Set(mount,"mass",885f);Set(mount,"emptyCost",.2f);Set(mount,"drag",.08f);Set(mount,"emptyDrag",.08f);
  Set(mount,"GroundSafety",false);Set(mount,"GearSafety",true);
  var wm=components.Single(o=>o.GetType().Name=="WeaponManager");var so=new SerializedObject(wm);
  var sets=so.FindProperty("hardpointSets");int index=sets.arraySize;sets.arraySize++;
  var set=sets.GetArrayElementAtIndex(index);set.FindPropertyRelative("name").stringValue="Dorsal picket";
  set.FindPropertyRelative("precludingHardpointSets").ClearArray();set.FindPropertyRelative("SymmetryWithPrev").boolValue=false;
  var opts=set.FindPropertyRelative("weaponOptions");opts.arraySize=2;opts.GetArrayElementAtIndex(0).objectReferenceValue=null;opts.GetArrayElementAtIndex(1).objectReferenceValue=mount;
  var points=set.FindPropertyRelative("hardpoints");points.arraySize=1;var hard=points.GetArrayElementAtIndex(0);
  var rack=new GameObject("V19 dorsal socket").transform;rack.SetParent(craft.transform,false);rack.localPosition=new Vector3(0,1.05f,-2.895f);
  var body=nodes.First(t=>t.name=="fuselage_R");rack.SetParent(body,true);
  hard.FindPropertyRelative("transform").objectReferenceValue=rack;
  hard.FindPropertyRelative("part").objectReferenceValue=body.GetComponent(asm.GetType("UnitPart",true));
  foreach(var field in new[]{"Pylon","Plug","editorCameraPoint"})hard.FindPropertyRelative(field).objectReferenceValue=null;
  foreach(var field in new[]{"BuiltInTurrets","BuiltInWeapons","bayDoors","pylonOptions"})hard.FindPropertyRelative(field).ClearArray();
  hard.FindPropertyRelative("HardpointIndex").intValue=9;
  so.ApplyModifiedPropertiesWithoutUndo();
 }
 public static void Run(){
  if(AssetDatabase.IsValidFolder(root.TrimEnd('/')))throw new Exception("Move previous build out of Mods first");
  if(!AssetDatabase.IsValidFolder("Assets/Blueprinter/Mods"))AssetDatabase.CreateFolder("Assets/Blueprinter","Mods");
  AssetDatabase.CreateFolder("Assets/Blueprinter/Mods","Nautilus");
  var d=Save(Object.Instantiate(AssetDatabase.LoadMainAssetAtPath(game+"MonoBehaviour/VTOLTrainer1_PLACEHOLDER.asset")),"NautilusDefinition");
  var p=Save(Object.Instantiate(AssetDatabase.LoadMainAssetAtPath(game+"MonoBehaviour/VTOLTrainer1Parameters_PLACEHOLDER.asset")),"NautilusParameters");
  Set(d,"jsonKey",key);Set(d,"unitName","V-19 Nautilus");Set(d,"bogeyName","Nautilus");Set(d,"code","V-19");
  var ps=new SerializedObject(p);ps.FindProperty("liveries").ClearArray();ps.ApplyModifiedPropertiesWithoutUndo();
  Set(p,"aircraftName","V-19 Nautilus");Set(d,"WorkshopTag",key);
  var path=root+"Plan.png";File.Copy("Plan.png",path);AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
  var imp=(TextureImporter)AssetImporter.GetAtPath(path);imp.textureType=TextureImporterType.Sprite;
  imp.spriteImportMode=SpriteImportMode.Single;imp.alphaIsTransparency=true;imp.SaveAndReimport();
  var mark=AssetDatabase.LoadAssetAtPath<Sprite>(path);if(!mark)throw new Exception("Missing plan icon");
  foreach(var field in new[]{"mapIcon","hostileIcon","friendlyIcon"})Set(d,field,mark);
  Set(d,"description","Maritime radar picket with all-around radar and an optional dorsal RAM-45 launcher. Retract gear for water operations.");
  Set(d,"aircraftParameters",p);Set(d,"width",15.71f);Set(d,"length",13.31f);
  craft=Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(game+"GameObject/VTOLTrainer1_PLACEHOLDER.prefab"));
  craft.name="Nautilus";
  var ac=craft.GetComponents<MonoBehaviour>().First(x=>x&&x.GetType().Name=="Aircraft");
  Set(ac,"definition",d);
  var duct=craft.GetComponentsInChildren<MonoBehaviour>(true).Single(x=>x&&x.GetType().Name=="DuctedThrustSystem");
  var soDuct=new SerializedObject(duct);var curve=soDuct.FindProperty("thrustAtAirspeed");
  var power=curve.animationCurveValue;var keys=power.keys;
  if(Mathf.Abs(power.Evaluate(0)-100000)>1)throw new Exception("Unexpected reference power");
  for(int i=0;i<keys.Length;i++){
   keys[i].value*=1.32f;keys[i].inTangent*=1.32f;keys[i].outTangent*=1.32f;
  }
  power.keys=keys;curve.animationCurveValue=power;soDuct.ApplyModifiedPropertiesWithoutUndo();
  foreach(var r in craft.GetComponentsInChildren<MeshRenderer>(true)){
   if(r.name.Contains("_int")||r.name.Contains("gearLight")||r.name.Contains("Seat")||r.name=="tacscreen"||r.name.Contains("warningLights")||r.name.Contains("navlight"))continue;
   var mf=r.GetComponent<MeshFilter>();if(mf)mf.sharedMesh=null;
  }
  Exterior();
  var so=new SerializedObject(ac);var ext=so.FindProperty("exteriorRenderers");
  ext.arraySize=exterior.Count;for(int i=0;i<exterior.Count;i++)ext.GetArrayElementAtIndex(i).objectReferenceValue=exterior[i];
  so.ApplyModifiedPropertiesWithoutUndo();
  var prefab=PrefabUtility.SaveAsPrefabAsset(craft,root+"Nautilus.prefab");
  Object.DestroyImmediate(craft);Set(d,"unitPrefab",prefab);
  var op=ScriptableObject.CreateInstance<OpAddAircraftToHangars>();op.aircraftJsonKey=key;
  foreach(string unit in new[]{"hangar_med","shelter1","revetment1"}){
   var go=AssetDatabase.LoadAssetAtPath<GameObject>(game+"GameObject/"+unit+"_PLACEHOLDER.prefab");
   var names=go.GetComponentsInChildren<MonoBehaviour>(true).Where(x=>x&&x.GetType().Name=="Hangar").Select(x=>x.name.Replace("_PLACEHOLDER","")).Distinct().ToList();
   Debug.Log("NAUTILUS hangars "+unit+" "+string.Join(",",names));
   if(names.Count>0)op.hangars.Add(new OpAddAircraftToHangars.HangarTarget{hangarUnitJsonKey=unit,hangarNames=names});
  }
  Save(op,"Airfields");AssetDatabase.SaveAssets();AssetDatabase.Refresh();
  var dest=Path.GetFullPath("NautilusExport");Directory.CreateDirectory(dest);
  ModBuilder.Build("Nautilus","Nautilus","0.9.3",dest);
  Debug.Log("NAUTILUS BUILT "+Directory.GetFiles(dest,"*.nobp").Length);
 }
}












