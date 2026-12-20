using UnityEngine;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using HarmonyLib;

public sealed class NautilusDamage:MonoBehaviour {
 // Build once on the V-19 asset. Never modify a shared game mesh.
 static readonly Dictionary<Mesh,Mesh> massShapes=new Dictionary<Mesh,Mesh>();
 public static void Fit(GameObject root){
  var tr=root.transform;
  var parts=root.GetComponentsInChildren<AeroPart>(true).ToDictionary(u=>u.name);
  var tail=parts["tail"];var rudder=parts["rudder"];
  // Donor has one two-storey fin. Both new fins and the common servo attach to the tail.
  foreach(var p in new[]{parts["vstab2"],rudder}){
   p.transform.SetParent(tail.transform,true);
   foreach(var joint in p.Joints)joint.connectedPart=tail;
  }
  var craft=root.GetComponent<Aircraft>();
  var panels=V19Gear.Panels(craft).ToList();
  foreach(var r in panels.ToArray()){
   if(!r)continue;
   var t=r.transform;
   if(t.parent.name=="rudder_visible"&&(r.name=="V19_Skin"||r.name=="V19_Return")){
    var go=new GameObject(r.name);go.layer=r.gameObject.layer;
    go.transform.SetParent(t.parent,false);go.transform.localPosition=t.localPosition;go.transform.localRotation=t.localRotation;go.transform.localScale=t.localScale;
    go.AddComponent<MeshFilter>();var twin=go.AddComponent<MeshRenderer>();twin.sharedMaterials=r.sharedMaterials;panels.Add(twin);
    var src=r.GetComponent<MeshFilter>().sharedMesh;
    var v=src.vertices;var tri=src.triangles;
    foreach(var half in new[]{r,twin}){
     var mesh=Instantiate(src);
     var faces=new List<int>();
     for(int i=0;i<tri.Length;i+=3)if((v[tri[i]].x<0)==(half==r)){
      faces.Add(tri[i]);faces.Add(tri[i+1]);faces.Add(tri[i+2]);
     }
     mesh.SetTriangles(faces,0);
     var bounds=new Bounds(v[faces[0]],Vector3.zero);
     foreach(int k in faces)bounds.Encapsulate(v[k]);
     mesh.bounds=bounds;half.GetComponent<MeshFilter>().sharedMesh=mesh;
    }
   }
   if(r.name=="V19_Rotor"||r.name=="V19_Detail"&&r.sharedMaterial.name.Contains("Throat"))
    t.SetParent(parts["intake_"+t.parent.name.Last()].transform,true);
   if(r.name.StartsWith("V19_Vector")){
    char side=r.name.Last();t.SetParent(parts[side=='C'?"nozzle_main":"wingroot_R"+side].transform,true);
   }
  }
  AccessTools.Field(typeof(Aircraft),"exteriorRenderers").SetValue(craft,panels.ToArray());
  AccessTools.Field(typeof(UnitPart),"criticalPart").SetValue(parts["Nautilus"],true);
  int count=0;
  using(var file=new BinaryReader(typeof(NautilusDamage).Assembly.GetManifestResourceStream("V19.Hulls"))){
   while(file.BaseStream.Position<file.BaseStream.Length){
    string key="";char c;while((c=file.ReadChar())!=0)key+=c;
    var p=parts[key.Split('#')[0]];
    var mc=p.GetComponent<MeshCollider>();
    if(key.Contains("#")){
     var extra=p.gameObject.AddComponent<MeshCollider>();
     extra.sharedMaterial=mc.sharedMaterial;mc=extra;
    }
    var verts=new Vector3[file.ReadInt32()];var tri=new int[file.ReadInt32()];
    for(int i=0;i<verts.Length;i++)verts[i]=p.transform.InverseTransformPoint(tr.TransformPoint(file.ReadSingle(),file.ReadSingle(),file.ReadSingle()));
    for(int i=0;i<tri.Length;i++)tri[i]=file.ReadInt32();
    var mesh=new Mesh{name="V19 "+key,vertices=verts,triangles=tri};
    massShapes[mesh]=mc.sharedMesh;
    mc.convex=true;mc.sharedMesh=mesh;count++;
   }
  }
  Debug.Log("V19 fitted hulls="+count);
 }
 // Let the simulator calculate load-dependent mass properties using the 0.9.4
 // shapes. Exchange the contact geometry before the next physics step.
 [HarmonyPatch(typeof(Aircraft),"SetComplexPhysics")]
 static class Dynamics {
  public static void Prefix(Aircraft __instance,out Dictionary<MeshCollider,Mesh> __state){
   __state=null;
   if(!__instance.definition||__instance.definition.jsonKey!="v19_nautilus")return;
   __state=new Dictionary<MeshCollider,Mesh>();
   foreach(var p in __instance.partLookup.Where(u=>u&&!u.IsDetached()))
    foreach(var c in p.GetComponents<MeshCollider>()){
     if(!c.enabled||!c.sharedMesh||!massShapes.TryGetValue(c.sharedMesh,out var baseline))continue;
     __state[c]=c.sharedMesh;
     if(baseline)c.sharedMesh=baseline;else c.enabled=false;
    }
  }
  public static void Postfix(Dictionary<MeshCollider,Mesh> __state){
   if(__state==null)return;
   foreach(var pair in __state){
    var c=pair.Key;var rb=c.attachedRigidbody;
    if(rb&&c.enabled){
     var com=rb.centerOfMass;var tensor=rb.inertiaTensor;var basis=rb.inertiaTensorRotation;
     rb.centerOfMass=com;rb.inertiaTensor=tensor;rb.inertiaTensorRotation=basis;
    }
    c.sharedMesh=pair.Value;c.enabled=true;
   }
   var all=__state.Keys.ToArray();
   for(int i=0;i<all.Length;i++)for(int j=0;j<i;j++)
    if(all[i].attachedRigidbody!=all[j].attachedRigidbody)Physics.IgnoreCollision(all[i],all[j]);
  }
 }
 // Fuel and mounted stores are assigned after the first SetComplexPhysics.
 // Re-evaluate on a material load change, retaining any explicit balance points.
 readonly Dictionary<AeroPart,float> loadedMass=new Dictionary<AeroPart,float>();
 Aircraft owner;
 void RefreshLoad(){
  if(!owner||owner.disabled||!owner.rb)return;
  foreach(var unit in owner.partLookup){
   if(!(unit is AeroPart p)||!p||p.IsDetached()||p.HasSimplePhysics()||!p.rb)continue;
   var rb=p.rb;
   if(loadedMass.TryGetValue(p,out var last)&&Mathf.Abs(rb.mass-last)<last*.015f)continue;
   loadedMass[p]=rb.mass;
   var shapes=p.GetComponents<MeshCollider>().Where(c=>c.enabled&&c.sharedMesh&&massShapes.ContainsKey(c.sharedMesh)).ToArray();
   var original=shapes.Select(c=>c.sharedMesh).ToArray();
   if(shapes.Length==0)continue;
   foreach(var c in shapes){
    var m=massShapes[c.sharedMesh];if(m)c.sharedMesh=m;else c.enabled=false;
   }
   if(!p.CenterOfMass||p.gameObject==gameObject)rb.ResetCenterOfMass();
   rb.ResetInertiaTensor();
   var pos=rb.centerOfMass;var inertia=rb.inertiaTensor;var rotation=rb.inertiaTensorRotation;
   rb.centerOfMass=pos;rb.inertiaTensor=inertia;rb.inertiaTensorRotation=rotation;
   for(int i=0;i<shapes.Length;i++){shapes[i].sharedMesh=original[i];shapes[i].enabled=true;}
   // Unity clears ignored contacts when a collider is disabled.
   if(shapes.Length>1)foreach(var c in shapes.Skip(1))
    foreach(var other in owner.partLookup)if(other&&other!=p)
     foreach(var hull in other.GetComponents<MeshCollider>())if(hull.enabled)Physics.IgnoreCollision(c,hull);
  }
 }
 void Start(){
  owner=GetComponent<Aircraft>();RefreshLoad();InvokeRepeating(nameof(RefreshLoad),.35f,1);
  var a=GetComponent<Aircraft>();var panels=V19Gear.Panels(a);
  var parts=a.partLookup.Where(p=>p).ToDictionary(p=>p.name);
  var servo=(AeroPart)parts["rudder"];
  // Unload secondary ties so that a child cannot hold a severed parent in place.
  foreach(var parent in parts.Values.Cast<AeroPart>())
   parent.OnDetach+=p=>{
    foreach(var other in parts.Values.Cast<AeroPart>())
     if(other&&!other.IsDetached())other.BreakJointsToPart(parent);
   };
  foreach(var part in parts.Values.Cast<AeroPart>()){
   if(part.gameObject==gameObject)continue;
   part.onApplyDamage+=hit=>{
    if(hit.hitPoints>0||part.IsDetached()||!a.IsServer||part.HasSimplePhysics())return;
    part.BreakAllJoints();
    a.BreakPart(part.id,part.rb.linearVelocity,part.transform.position-transform.position);
   };
  }
  foreach(var fin in new[]{parts["vstab1"],parts["vstab2"]}){
   var collider=servo.GetComponents<MeshCollider>().First(c=>c.sharedMesh.name.EndsWith("#R")==(fin.name=="vstab2"));
   fin.OnDetach+=p=>{
    if(!servo||servo.IsDetached()||!collider||!collider.enabled)return;
    collider.enabled=false;servo.SetWingArea(Mathf.Max(0,servo.WingArea-.5f));
   };
  }
  foreach(var g in panels.Where(r=>r&&r.name=="V19_Skin").GroupBy(r=>r.GetComponentInParent<UnitPart>())){
   var part=g.Key;if(!part)continue;
   var paint=g.ToArray();
   part.onApplyDamage+=hit=>Tint(paint,hit.hitPoints);
   part.OnDetach+=p=>Tint(paint,Mathf.Min(14,p.hitPoints));
  }
 }
 static void Tint(Renderer[] paint,float hp){
  var props=new MaterialPropertyBlock();
  foreach(var r in paint)if(r){
   r.GetPropertyBlock(props);
   props.SetColor("_BaseColor",Color.Lerp(new Color(.22f,.19f,.165f),Color.white,Mathf.SmoothStep(0,1,Mathf.Clamp01(hp*.01f))));
   r.SetPropertyBlock(props);
  }
 }
 [HarmonyPatch(typeof(UnitPart),"Repair")]
 static class Clean {
  static void Postfix(UnitPart __instance){
   if(__instance.parentUnit is Aircraft a&&a&&a.GetComponent<NautilusDamage>())
    Tint(V19Gear.Panels(a).Where(r=>r&&r.name=="V19_Skin"&&r.GetComponentInParent<UnitPart>()==__instance).ToArray(),100);
  }
 }
}
