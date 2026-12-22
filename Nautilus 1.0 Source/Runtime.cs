using Loadout=NuclearOption.SavedMission.Loadout;
using System.Linq;
using UnityEngine;
using BepInEx;
using HarmonyLib;
[BepInPlugin("local.nautilus.v19","V-19 Hull","0.9.9")]
[BepInDependency("com.nikkorap.blueprinter")]
public sealed class NautilusRuntime:BaseUnityPlugin {
 void Awake(){new Harmony("local.nautilus.v19").PatchAll(typeof(NautilusRuntime).Assembly);}
 // The native controller integrates its PD output into pitch trim. At low
 // dynamic pressure the differential nozzles need more rate damping.
 [HarmonyPatch(typeof(ControlsFilter.FlyByWire),"Filter")]
 static class ApproachGains {
  static void Prefix(Aircraft aircraft,ref float ___pFactorFast,ref float ___dFactorFast,ref float ___rollTightness, out Vector3 __state){
   __state=Vector3.zero;
   if(!aircraft||!aircraft.TryGetComponent<HullSupport>(out _))return;
   __state=new Vector3(___pFactorFast,___dFactorFast,___rollTightness);
   float blend=Mathf.SmoothStep(0,1,Mathf.InverseLerp(130,50,aircraft.speed));
   ___pFactorFast*=1-.46f*blend;
   ___dFactorFast*=1+2.6f*blend;
   // Preserve slow-flight gain and strengthen response at cruise.
   ___rollTightness*=Mathf.Lerp(1.8f,3f,blend);
  }
  static void Postfix(Vector3 __state,ref float ___pFactorFast,ref float ___dFactorFast,ref float ___rollTightness){
   if(__state==Vector3.zero)return;
   ___pFactorFast=__state.x;___dFactorFast=__state.y;___rollTightness=__state.z;
  }
 }
 AircraftDefinition ready;
 void Update(){
  if(ready||Encyclopedia.Lookup==null||!Encyclopedia.Lookup.TryGetValue("v19_nautilus",out var entry)||!Encyclopedia.Lookup.TryGetValue("VTOLTrainer1",out var src))return;
  var p=((AircraftDefinition)entry).aircraftParameters;
  if(!p)return;
  if(p.liveries==null||p.liveries.Count==0)p.liveries=((AircraftDefinition)src).aircraftParameters.liveries.ToList();
  var original=(AircraftDefinition)src;
  var choices=original.aircraftParameters.liveries;
  AircraftParameters.Livery Scheme(string name,int i)=>new AircraftParameters.Livery{name=name,faction=choices[i].faction,assetReference=choices[i].assetReference};
  p.liveries=new System.Collections.Generic.List<AircraftParameters.Livery>{Scheme("PALA Factory Blue",3),Scheme("BDF Grey",0)};
  var native=original.unitPrefab.GetComponentsInChildren<MeshRenderer>(true).FirstOrDefault(r=>r.name=="canopy_F"&&r.sharedMaterial);
  if(native)foreach(var r in entry.unitPrefab.GetComponentsInChildren<MeshRenderer>(true))if(r.name=="V19_Deck"&&r.sharedMaterial&&r.sharedMaterial.name.Contains("Visor"))r.sharedMaterial=native.sharedMaterial;
  var wm=entry.unitPrefab.GetComponentInChildren<WeaponManager>(true);
  wm.hardpointSets.Last().hardpoints[0].HardpointIndex=9;
  var tr=entry.unitPrefab.transform;
  foreach(var t in tr.GetComponentsInChildren<Transform>(true)){
   // Slipstream emitters must sit on the extended Nautilus surfaces.
   if(t.name=="wingtipvortex_L"||t.name=="wingtipvortex_R")
    t.position=tr.TransformPoint(t.name.EndsWith("_L")?-7.802f:7.802f,.753f,-2.267f);
   if(t.name=="wingVapor_L"||t.name=="wingVapor_R")
    t.position=tr.TransformPoint(t.name.EndsWith("_L")?-2.88f:2.88f,.57f,.69f);
   if(t.name=="navlight_L_effects"||t.name=="navlight_R_effects")t.position=tr.TransformPoint(t.name.Contains("_L_")?-7.792f:7.792f,.763f,-1.767f);
  }
  var pod=wm.hardpointSets.Last().weaponOptions.Single(m=>m&&m.jsonKey=="v19_ram45_compact6");
  Debug.Log($"V19 equipment {pod?.jsonKey} nativeGlass={!!native}");
  var old=wm.hardpointSets;
  var mixed=TernBay.Make(pod,false);var scouts=TernBay.Make(pod,true);var options=old.SelectMany(x=>x.weaponOptions).Where(x=>x).ToArray();
  WeaponMount Get(string key)=>key==null?null:options.Concat(new[]{mixed,scouts}).First(x=>x.jsonKey==key);
  HardpointSet Pair(int idx,string name,params string[] keys){
   var set=old[idx];set.name=name;set.SymmetryWithPrev=false;set.precludingHardpointSets=new System.Collections.Generic.List<byte>();
   set.weaponOptions=keys.Select(Get).ToList();set.weaponOptions.Insert(0,null);return set;
  }
  const string ir="AAM1_single",rad="AAM2_single",pair="AAM1_double",sea="AGM1_single";
  wm.hardpointSets=new[]{Pair(3,"Maritime inner",ir,pair,sea,"AGM1_double"),Pair(4,"Patrol outer",ir,rad,sea),Pair(5,"Wing rails",ir,rad),Pair(6,"Dorsal picket",pod.jsonKey)};
  wm.hardpointSets.Last().weaponOptions.AddRange(new[]{mixed,scouts});
  StandardLoadout Role(string name,float fuel,string inner=null,string outer=null,string tip=null,string pack=null){
   var list=new[]{inner,outer,tip,pack}.Select(k=>k==null?Loadout.Mount.Empty:Loadout.Mount.FromWeaponMountSafe(Get(k))).ToList();
   return new StandardLoadout{Name=name,FuelRatio=fuel,loadout=new Loadout(list)};
  }
  p.StandardLoadouts=new[]{Role("Maritime patrol",.66f,null,ir,rad),Role("Ferry",1f),Role("Surface escort",.6f,sea,null,ir),Role("Air patrol",.6f,pair,rad,ir),Role("Maritime picket",.54f,null,null,ir,pod.jsonKey),Role("Mixed",.54f,null,null,ir,mixed.jsonKey),Role("Scout pair",.54f,null,null,ir,scouts.jsonKey)};
  p.DefaultPlayerLoadout=p.StandardLoadouts[0].loadout.Clone();
  // Keep the canted tail pitch-only. Limit the ailerons to useful
  // incidence at full stick and speed up the return to neutral.
  var rollRange=AccessTools.Field(typeof(ControlSurface),"rollRange");
  var servo=AccessTools.Field(typeof(ControlSurface),"servoSpeed");
  foreach(var surface in tr.GetComponentsInChildren<ControlSurface>(true)){
   if(surface.name=="aileron_L"||surface.name=="aileron_R"){
    // Limit deep deflection at full stick, and return to neutral promptly.
    rollRange.SetValue(surface,surface.name=="aileron_L"?-22f:22f);
    servo.SetValue(surface,125f);
   }
  }
  // Retain the donor's thrust-ratio scaling, 100 m/s cutoff and damage
  // checks. Only tune the opposed wing reaction jets on this prefab.
  foreach(var system in tr.GetComponentsInChildren<ReactionControlSystem>(true)){
   var jets=(System.Array)AccessTools.Field(typeof(ReactionControlSystem),"thrusters").GetValue(system);
   if(jets==null)continue;
   foreach(var jet in jets){
    if(jet==null)continue;
    var type=jet.GetType();
    var axis=(Vector3)AccessTools.Field(type,"axisControlFactor").GetValue(jet);
    if(Mathf.Abs(axis.z)!=1||axis.x!=0||axis.y!=0)continue;
    AccessTools.Field(type,"thrustMin").SetValue(jet,-6500f);
    AccessTools.Field(type,"thrustMax").SetValue(jet,6500f);
   }
  }
  // Native speed-scheduled inboard lift. Leave the clean wing and stall curves intact.
  foreach(var device in tr.GetComponentsInChildren<HighLiftDevice>(true))
   if(device.name.StartsWith("wing1_"))
    AccessTools.Field(typeof(HighLiftDevice),"deployedArea").SetValue(device,2.35f);
  float area=0;
  foreach(var aero in tr.GetComponentsInChildren<AeroPart>(true)){
   var key=aero.name.Split('_')[0];
   void Panel(float square,float x,float y,float z,float incidence=0){
    aero.SetWingArea(square);
    var normal=aero.LiftNormal?aero.LiftNormal:aero.transform;
    // Incidence belongs to the aerodynamic basis. Keep the joint, mesh and servo frames intact.
    if(incidence!=0){
     var frame=new GameObject("V19 airfoil").transform;
     frame.SetParent(normal,false);
     frame.localRotation=Quaternion.Euler(-incidence,0,0);
     AccessTools.Field(typeof(AeroPart),"liftNormal").SetValue(aero,frame);
     normal=frame;
    }
    bool left=aero.name.EndsWith("L")||aero.name=="vstab1";
    var center=tr.TransformPoint(left?-x:x,y,z);
    AccessTools.Field(typeof(AeroPart),"centerOfLift").SetValue(aero,normal.InverseTransformPoint(center));
   }
   switch(key){
    case "wingroot":bool aft=aero.name.StartsWith("wingroot_R");
     Panel(aero.WingArea,1.98f,.47f,aft?-1.42f:1.06f,2.05f);break;
    case "intake":Panel(.5f,1.91f,.57f,1.95f);break;
    // A single native rudder drives the pair. Its resultant stays on centreline.
    case "vstab1":case "vstab2":Panel(1.25f,1.89f,1.93f,-5.22f);break;
    case "rudder":Panel(1,0,2.15f,-6.09f);break;
    case "elevator":Panel(2.4f,2.34f,1.27f,-5.65f);break;
    case "wing1":Panel(3.7311f,3.622f,.450f,-.50f,2.0f);break;
    // Aileron camber changes lift over the adjoining wing as well.
    // Split the outer panel at constant area and neutral first moment.
    case "wing2":Panel(3.3011f,5.3535f,.4893f,-.5986f,1.72f);break;
    case "wingtip":Panel(.8624f,7.383f,.684f,-1.52f,1.15f);break;
    case "flap":Panel(.9251f,4.006f,.440f,-2.178f,1.9f);break;
    case "aileron":Panel(2f,6.105f,.535f,-2.141f,1.598f);break;
   }
   if(key.StartsWith("wing")||key=="flap"||key=="aileron")area+=aero.GetWingArea();
  }
  Debug.Log($"V19 area={area:F3}");
  var eye=new GameObject("Nautilus eye").transform;eye.SetParent(tr,false);eye.localPosition=new Vector3(0,1.405f,2.495f);
  eye.SetParent(tr.GetComponentsInChildren<Transform>(true).First(t=>t.name=="cockpit_R"),true);
  tr.GetComponent<Aircraft>().cockpitViewPoint=eye;
  var target=entry.unitPrefab;int repaired=0;
  foreach(var c in target.GetComponentsInChildren<UnityEngine.Collider>(true)){
   if(c.isTrigger||c.sharedMaterial)continue;
   var peer=original.unitPrefab.GetComponentsInChildren<UnityEngine.Collider>(true).FirstOrDefault(x=>x.GetType()==c.GetType()&&!x.isTrigger&&x.sharedMaterial&&x.sharedMaterial.name=="Metal"&&(x.name==c.name||(x.gameObject==original.unitPrefab&&c.gameObject==target)));
   if(peer){c.sharedMaterial=peer.sharedMaterial;repaired++;}
  }
  Finish.Apply(target);BindAudio(target,original.unitPrefab);NautilusDamage.Fit(target);NautilusCabin.Bind(target,original.unitPrefab);
  Logger.LogInfo($"Metal bindings {repaired}");
  ready=(AircraftDefinition)entry;Logger.LogInfo("V-19 native livery references bound");
 }
 // Unity 2022 exports m_audioClip. The 0.35 player reads AudioSource.resource.
 // Match individual channels by relative node path, sibling occurrence and component order.
 void BindAudio(GameObject target,GameObject stock){
  int restored=0,missed=0;
  Transform Peer(Transform node){
   if(node==target.transform)return stock.transform;
   var parent=Peer(node.parent);if(!parent)return null;
   int ordinal=0;
   for(int i=0;i<node.GetSiblingIndex();i++)if(node.parent.GetChild(i).name==node.name)ordinal++;
   foreach(Transform child in parent)if(child.name==node.name&&ordinal--==0)return child;
   return null;
  }
  foreach(var dst in target.GetComponentsInChildren<AudioSource>(true)){
   var peer=Peer(dst.transform);
   var index=System.Array.IndexOf(dst.GetComponents<AudioSource>(),dst);
   var src=peer?peer.GetComponents<AudioSource>().ElementAtOrDefault(index):null;
   if(!src){missed++;continue;}
   if(src.resource&&!dst.resource){
    dst.resource=src.resource;dst.playOnAwake=src.playOnAwake;dst.loop=src.loop;
    dst.outputAudioMixerGroup=src.outputAudioMixerGroup;restored++;
   }
  }
  Logger.LogInfo($"Stock audio restored={restored} unmatched={missed}");
 }
 [HarmonyPatch(typeof(NuclearOption.PhysicalHUD.PhysicalNozzleGauge),"Initialize")]
 class PhysicalBinding {
  static void Postfix(Aircraft aircraft,ref INozzleGauge ___system){
   if(aircraft&&aircraft.definition&&aircraft.definition.jsonKey=="v19_nautilus"&&___system==null)
    ___system=aircraft.GetComponentInChildren<DuctedThrustSystem>(true);
  }
 }
 // Physical HUD settings can restore the template text while the angle cache
 // still holds the current value. Reassert the measured text on our gauge only.
 [HarmonyPatch(typeof(NuclearOption.PhysicalHUD.PhysicalNozzleGauge),"Refresh")]
 class PhysicalReadback {
  static readonly string[] labels=Enumerable.Range(0,111).Select(i=>"NOZZLE "+i+"\u00B0").ToArray();
  static void Postfix(INozzleGauge ___system,TMPro.TextMeshPro ___nozzleText){
   if(!(___system is DuctedThrustSystem duct)||!duct||!___nozzleText||!___nozzleText.enabled||!duct.TryGetComponent<HullSupport>(out _))return;
   int degrees=Mathf.Clamp(Mathf.RoundToInt(duct.GetNozzleAngle()),0,110);
   if(___nozzleText.text!=labels[degrees])___nozzleText.text=labels[degrees];
  }
 }
 [HarmonyPatch(typeof(NozzleGauge),"Initialize")]
 class GaugeBinding {
  static void Postfix(Aircraft aircraft,ref INozzleGauge ___system){
   if(aircraft&&aircraft.definition&&aircraft.definition.jsonKey=="v19_nautilus"&&___system==null)
    ___system=aircraft.GetComponentInChildren<DuctedThrustSystem>(true);
  }
 }
 [HarmonyPatch(typeof(Aircraft),"Awake")]
 class Link {
  static void Postfix(Aircraft __instance){
   if(__instance.definition&&__instance.definition.jsonKey=="v19_nautilus"&&!__instance.GetComponent<HullSupport>())
   {
    __instance.gameObject.AddComponent<NautilusCabin>();__instance.gameObject.AddComponent<NautilusDamage>();__instance.gameObject.AddComponent<MarineRig>();__instance.gameObject.AddComponent<Airframe>();__instance.gameObject.AddComponent<V19Gear>();__instance.gameObject.AddComponent<V19Cassette>();__instance.gameObject.AddComponent<TernBay>();
    __instance.gameObject.AddComponent<HullSupport>();
   }
  }
 }
}






public sealed class MarineRig:MonoBehaviour {
 struct Joint {
  public Transform t;
  public Quaternion rest;
  public UnitPart part;
  public bool fan;
  public float direction;
 }
 Joint[] joints;
 Turbofan engine;
 DuctedThrustSystem duct;
 Aircraft craft;
 float rotation;
 // Part pivots and the ceramic rim station come from Parts.py. Native thrust
 // transforms also apply forces, so only move the thermal effects.
 void Start(){
  var jets=craft.partLookup.Where(u=>u).SelectMany(u=>u.GetComponentsInChildren<JetNozzle>(true)).Distinct().ToArray();
  var central=jets.FirstOrDefault(j=>j.name=="nozzle_main_U");
  var haze=AccessTools.Field(typeof(JetNozzle),"heatHaze");
  if(!central||haze==null)return;
  var system=AccessTools.Field(haze.FieldType,"system");
  var original=system?.GetValue(haze.GetValue(central)) as ParticleSystem;
  if(!original)return;
  int count=0;
  foreach(var nozzle in jets){
   string id=nozzle==central?"C":nozzle.name=="nozzle_FL"?"L":nozzle.name=="nozzle_FR"?"R":null;
   if(id==null)continue;
   var ring=joints.FirstOrDefault(j=>j.t&&j.t.name=="V19_Vector"+id);
   if(!ring.t)continue;
   var fx=nozzle==central?original:Instantiate(original,ring.t,false);
   var anchor=fx.transform;
   anchor.SetParent(ring.t,false);
   anchor.name="V19 heat "+id;
   anchor.localPosition=Vector3.back*.906f;
   anchor.localRotation=Quaternion.Euler(0,180,0);
   fx.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
   // Preserve the native update loop and its per-engine RPM, speed and thrust curves.
   var settings=haze.GetValue(nozzle);
   system.SetValue(settings,fx);
   AccessTools.Method(haze.FieldType,"Initialize").Invoke(settings,null);
   haze.SetValue(nozzle,settings);
   count++;
  }
  Debug.Log("V19 nozzle effects="+count);
 }
 void Awake(){
  craft=GetComponent<Aircraft>();engine=GetComponentInChildren<Turbofan>(true);
  duct=GetComponentInChildren<DuctedThrustSystem>(true);
  joints=V19Gear.Panels(craft).Where(r=>r).Select(r=>r.transform)
   .Where(t=>t.name=="V19_Rotor"||t.name.StartsWith("V19_Vector"))
   .Select(t=>new Joint{t=t,rest=t.localRotation,part=t.GetComponentInParent<UnitPart>(true),fan=t.name=="V19_Rotor",direction=transform.InverseTransformPoint(t.position).x<0?-1:1}).ToArray();
 }
 void LateUpdate(){
  if(!craft||craft.disabled||!duct)return;
  rotation=Mathf.Repeat(rotation+(engine?Mathf.Clamp01(engine.GetRPMRatio()):0)*Time.deltaTime*840,360);
  float tilt=duct.GetNozzleAngle();
  foreach(var j in joints){
   if(!j.t||(j.part&&j.part.IsDetached()))continue;
   j.t.localRotation=j.rest*(j.fan?Quaternion.AngleAxis(j.direction*rotation,Vector3.forward):Quaternion.AngleAxis(-tilt,Vector3.right));
  }
 }
}






