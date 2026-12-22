using System.Linq;
using System.Collections.Generic;
using System.IO;
using HarmonyLib;
using UnityEngine;

[DefaultExecutionOrder(490)]
public sealed class NautilusCabin:MonoBehaviour {
 static readonly Vector3 pivot=new Vector3(0,1.581f,.35f),centre=new Vector3(0,1.236f,2.84f);
 static readonly Vector3 hub=new Vector3(0,.39f,2.955f);
 static void Set(object obj,string name,object value)=>AccessTools.Field(obj.GetType(),name).SetValue(obj,value);
 static object Field(object obj,string name)=>AccessTools.Field(obj.GetType(),name).GetValue(obj);
 public static void Bind(GameObject root,GameObject stock){
  var craft=root.GetComponent<Aircraft>();var tr=root.transform;
  var pilot=craft.pilots[0];
  // The finished deck has one bucket, aft of the instrument arch.
  foreach(var spare in craft.pilots.Skip(1))spare.gameObject.SetActive(false);
  craft.pilots=new[]{pilot};
  var canopies=root.GetComponentsInChildren<Canopy>(true);
  var rear=canopies.Single(c=>c.name=="canopyFrame_R");
  var body=rear.attachedPart.transform;
  Set(pilot,"unitPart",rear.attachedPart);
  pilot.transform.SetParent(body,true);pilot.transform.position=tr.TransformPoint(0,.748f,2.425f);
  foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true)){
   if(r.name=="cockpit_F_int"||r.name.EndsWith("_int_simple")||r.name=="tacscreen"||r.name.StartsWith("warningLights")||r.name=="EjectionSeat")r.GetComponent<MeshFilter>().sharedMesh=null;
  }
  // The single V-19 clamshell replaces both donor hoods, including the simple interior LOD.
  foreach(var c in canopies)foreach(var mf in c.GetComponentsInChildren<MeshFilter>(true))mf.sharedMesh=null;
  foreach(var r in root.GetComponentsInChildren<MeshRenderer>(true))
   if(r.name.IndexOf("canopy",System.StringComparison.OrdinalIgnoreCase)>=0||r.name.Contains("Seat")){
    r.forceRenderingOff=true;
   }
  Transform Node(string name,Vector3 at,Transform parent){
   var node=new GameObject("V19_"+name).transform;node.SetParent(tr,false);
   node.localPosition=at;node.SetParent(parent,true);return node;
  }
  var hinge=Node("Hinge",pivot,body);
  var hood=rear.ejectionTransform;
  hood.SetParent(hinge,false);hood.localPosition=centre-pivot;hood.localRotation=Quaternion.identity;
  var hinges=(System.Array)Field(rear,"canopyHinges");var main=hinges.GetValue(0);
  Set(main,"transform",hinge);Set(main,"hingeAngle",-34f);
  var only=System.Array.CreateInstance(main.GetType(),1);only.SetValue(main,0);
  Set(rear,"canopyHinges",only);Set(craft,"canopies",new[]{rear});
  var panels=V19Gear.Panels(craft).ToList();
  var deck=panels.Where(r=>r&&r.name=="V19_Deck").ToArray();
  var materials=deck.ToDictionary(r=>r.sharedMaterial.name.StartsWith("Finish_")?r.sharedMaterial.name.Substring(7).Split(' ')[0]:"Visor");
  DeckFinish.Apply(materials);
  var stations=new Dictionary<string,Transform>{
   {"Mount",body},{"Hood",hood},{"Stick",Node("Stick",hub,body)},{"Throttle",Node("Throttle",Vector3.zero,body)},
   {"Left",Node("Left",Vector3.zero,body)},{"Right",Node("Right",Vector3.zero,body)},{"Chair",Node("Chair",Vector3.zero,body)}
  };
  var baseParts=new HashSet<string>();var changed=new HashSet<string>();
  MeshRenderer Glazing=null;
  using(var f=new BinaryReader(typeof(NautilusCabin).Assembly.GetManifestResourceStream("V19.Cabin"))){
   while(f.BaseStream.Position<f.BaseStream.Length){
    int length=f.ReadInt32(),count=f.ReadInt32(),indices=f.ReadInt32();
    var key=System.Text.Encoding.UTF8.GetString(f.ReadBytes(length)).Split('|');
    var tag=key[0];var mat=key[1];
    var v=new Vector3[count];var n=new Vector3[count];var uv=new Vector2[count];var tri=new int[indices];
    for(int i=0;i<count;i++){
     v[i]=new Vector3(f.ReadSingle(),f.ReadSingle(),f.ReadSingle());
     if(tag=="Collider")v[i]-=centre;
     n[i]=new Vector3(f.ReadSingle(),f.ReadSingle(),f.ReadSingle());uv[i]=new Vector2(f.ReadSingle(),f.ReadSingle());
    }
    for(int i=0;i<indices;i++)tri[i]=f.ReadInt32();
    var mesh=new Mesh{name="V19 "+tag+" "+mat,vertices=v,normals=n,uv=uv,triangles=tri};
    if(tag=="Collider"){
     var mc=(MeshCollider)rear.ejectionCollider;mc.convex=true;mc.sharedMesh=mesh;mc.enabled=false;continue;
    }
    if(mat!="Visor"&&materials[mat].sharedMaterial.IsKeywordEnabled("_NORMALMAP"))mesh.RecalculateTangents();
    if(tag=="Base"){
     materials[mat].GetComponent<MeshFilter>().sharedMesh=mesh;baseParts.Add(mat);continue;
    }
    bool tool=tag=="Rod"||tag=="Ram"||tag=="Axle";
    if(!tool)changed.Add(mat);
    for(int j=0;j<(tool&&tag!="Axle"?2:1);j++){
     var parent=tool?body:stations[tag];
     var t=Node("Deck",Vector3.zero,parent);
     t.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
     var mr=t.gameObject.AddComponent<MeshRenderer>();mr.sharedMaterial=materials[mat].sharedMaterial;
     if(mat=="Visor"){Glazing=mr;mr.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;}
     if(tool){
      var joint=Node(tag+j,Vector3.zero,body);
      t.SetParent(joint,false);t.localPosition=Vector3.zero;t.localRotation=Quaternion.identity;
      if(tag=="Axle"){joint.position=tr.TransformPoint(pivot-Vector3.right*.165f);joint.rotation=tr.rotation*Quaternion.Euler(0,90,0);joint.localScale=new Vector3(1,1,.33f);}
     }
     panels.Add(mr);
    }
   }
  }
  foreach(var mat in changed.Except(baseParts)){
   var r=materials[mat];r.GetComponent<MeshFilter>().sharedMesh=null;r.forceRenderingOff=true;panels.Remove(r);
  }
  Instruments.Bind(stock,materials);
  Set(craft,"exteriorRenderers",panels.ToArray());
  var inside=stock.GetComponentsInChildren<MeshRenderer>(true).FirstOrDefault(r=>r.name=="canopy_F_int"&&r.sharedMaterial);
  if(inside){
   Debug.Log($"INTERIOR shader={inside.sharedMaterial.shader.name} crack={inside.sharedMaterial.HasProperty("_Cracked_Amount")}");
   var inner=Node("InnerGlass",Vector3.zero,hood);
   var flipped=Instantiate(Glazing.GetComponent<MeshFilter>().sharedMesh);
   var triangles=flipped.triangles;System.Array.Reverse(triangles);flipped.triangles=triangles;
   flipped.normals=flipped.normals.Select(n=>-n).ToArray();flipped.RecalculateTangents();
   inner.gameObject.AddComponent<MeshFilter>().sharedMesh=flipped;
   var insidePane=inner.gameObject.AddComponent<MeshRenderer>();insidePane.sharedMaterial=inside.sharedMaterial;
   insidePane.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;insidePane.enabled=false;inner.gameObject.layer=3;
   Set(rear,"glassRenderers",new Renderer[]{insidePane});
  }else Set(rear,"glassRenderers",new Renderer[]{Glazing});
  Debug.Log($"V19 clamshell glass={Glazing.sharedMaterial.name} panels={panels.Count} hinge={hinge.name}");
 }
 Aircraft craft;Transform body,hinge,hood,stick,throttle,left,right,chair;
 readonly Transform[] rams=new Transform[2],rods=new Transform[2];
 SeatedPilot pose;
 public Canopy AttachedCanopy=>gone?null:canopy;
 Canopy canopy; Vector3 controlOrigin; Quaternion stickRest;
 void Awake(){
  craft=GetComponent<Aircraft>();pose=new SeatedPilot(craft.pilots[0]);
  canopy=((Canopy[])Field(craft,"canopies"))[0];hood=canopy.ejectionTransform;body=canopy.attachedPart.transform;
  Transform Get(string key)=>body.Find("V19_"+key);
  hinge=Get("Hinge");stick=Get("Stick");throttle=Get("Throttle");left=Get("Left");right=Get("Right");chair=Get("Chair");controlOrigin=throttle.localPosition;stickRest=stick.localRotation;
  for(int i=0;i<2;i++){rams[i]=Get("Ram"+i);rods[i]=Get("Rod"+i);}
 }
 // The game only calls its glass damage callback for damage, not for a repair.
 [HarmonyPatch(typeof(UnitPart),"Repair")]
 static class Restore {
  static void Postfix(UnitPart __instance){
   if(__instance.parentUnit is Aircraft a&&a&&a.TryGetComponent<NautilusCabin>(out var cab)&&
      cab.canopy&&cab.canopy.attachedPart==__instance&&cab.innerGlass){
    cab.innerGlass.material.SetFloat("_Cracked_Amount",0);
    a.UpdateCanopyAudioFilter();
   }
  }
 }
 bool gone;
 Renderer innerGlass,outerGlass;
 bool pilotView;
 void SelectPane(){
  // The training aircraft's interior shader carries its own reflection pattern.
  // Keep the clear outer surface for an intact canopy; its inner pass is for cracks.
  if(!innerGlass||!outerGlass||gone)return;
  bool cracked=pilotView&&canopy.GlassDamage>0;
  if(innerGlass.enabled!=cracked)innerGlass.enabled=cracked;
  if(outerGlass.enabled==cracked)outerGlass.enabled=!cracked;
 }
 public void Inside(bool enabled){
  if(!hood||gone)return;
  if(!innerGlass)innerGlass=hood.Find("V19_InnerGlass")?.GetComponent<Renderer>();
  if(!innerGlass)return;
  if(!outerGlass)outerGlass=hood.GetComponentsInChildren<MeshRenderer>(true).First(r=>r.name=="V19_Deck"&&r.GetComponent<MeshFilter>().sharedMesh.name=="V19 Hood Visor");
  pilotView=enabled;SelectPane();
 }
 void OnDestroy(){pose?.Release();if(innerGlass&&innerGlass.sharedMaterial&&innerGlass.sharedMaterial.name.EndsWith("(Instance)"))Destroy(innerGlass.sharedMaterial);}
 // Blend constant-speed travel into the stops without changing the game's
 // latch, launch timing, sound or OpenAmount. No discontinuity on reversal.
 public static float Travel(float t){
  const float edge=.18f;
  float x=Mathf.Min(t,1-t);
  float d=(x<edge?x*x/(2*edge):x-.5f*edge)/(1-edge);
  return t<.5f?d:1-d;
 }
 void LateUpdate(){
  if(!body||!hinge)return;
  if(!gone&&(!hood||hood.parent!=hinge)){
   gone=true;
   if(hood)foreach(var r in hood.GetComponentsInChildren<Renderer>(true)){r.gameObject.layer=0;r.enabled=r.name!="V19_InnerGlass";}
   foreach(var r in rams.Concat(rods))if(r)r.gameObject.SetActive(false);
   if(chair)chair.gameObject.SetActive(false);
  }
  if(!gone){
   SelectPane();
   hinge.localRotation=Quaternion.AngleAxis(-34f*Travel(canopy.OpenAmount),Vector3.right);
   for(int i=0;i<2;i++){
    float s=i==0?-1:1;
    var from=hinge.parent.TransformPoint(hinge.localPosition+new Vector3(s*.655f,1.08f,1.085f)-pivot);
    var to=hinge.TransformPoint(new Vector3(s*.748f,.94f,1.82f)-pivot);
    float length=Vector3.Distance(from,to);
    var q=Quaternion.LookRotation(to-from,body.up);
    var tube=rams[i];var rod=rods[i];
    tube.SetPositionAndRotation(from,q);tube.localScale=new Vector3(1,1,.606f);
    rod.SetPositionAndRotation(from+q*Vector3.forward*.60f,q);rod.localScale=new Vector3(1,1,length-.6f);
   }
  }
  if(!craft||!stick)return;
  if(craft.disabled){pose.Release();return;}
  var cmd=craft.GetInputs();if(cmd==null)return;
  stick.localRotation=stickRest*Quaternion.Euler(cmd.pitch*5.8f,0,-cmd.roll*5.2f);
  throttle.localPosition=controlOrigin+stickRest*new Vector3(0,0,(Mathf.Clamp01(cmd.throttle)-.5f)*.166f);
  var travel=stickRest*Vector3.forward*cmd.yaw*.056f;
  left.localPosition=controlOrigin-travel;right.localPosition=controlOrigin+travel;
  pose.Pose(stick,throttle,left,right);
 }
 // Native Update prioritises opening if both flags are set. Clear the opposite
 // latch on reversal and stop hinge motion before the ejection body goes free.
 [HarmonyPatch(typeof(Canopy),"OpenHinges")]
 static class Open {static void Prefix(Canopy __instance,ref bool ___closing){if(Ours(__instance))___closing=false;}}
 [HarmonyPatch(typeof(Canopy),"CloseHinges")]
 static class Close {static void Prefix(Canopy __instance,ref bool ___opening){if(Ours(__instance))___opening=false;}}
 [HarmonyPatch(typeof(Canopy),"Eject")]
 static class Release {static void Prefix(Canopy __instance,ref bool ___opening,ref bool ___closing){
  if(Ours(__instance))___opening=___closing=false;
 }}
 static bool Ours(Canopy c)=>c&&c.ejectionTransform&&c.ejectionTransform.parent&&c.ejectionTransform.parent.name=="V19_Hinge";
}
