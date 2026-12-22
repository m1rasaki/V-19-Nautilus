using UnityEngine;
public sealed class HullSupport:MonoBehaviour {
 Aircraft craft;
 static readonly Vector3[] points={new Vector3(-1.5f,-1.24f,-1.9f),new Vector3(1.5f,-1.24f,-1.9f),new Vector3(-1.5f,-1.24f,1.2f),new Vector3(1.5f,-1.24f,1.2f),new Vector3(0,-1.04f,3.4f),new Vector3(0,-.83f,-3.5f)};
 public int wet;
 void Awake(){craft=GetComponent<Aircraft>();}
 void FixedUpdate(){
 wet=0;
 if(!craft||craft.disabled||!craft.LocalSim||!craft.rb||craft.rb.isKinematic||!Datum.origin)return;
 var rb=craft.rb; float mass=0; foreach(var part in craft.partLookup)if(part&&!part.IsDetached())mass+=part.mass;
 float contact=0;
 foreach(var pt in points){
 var x=transform.TransformPoint(pt);
 if(!WaterManager.IsUnderWater(x,out var depth))continue;
 wet++;
 var v=rb.GetPointVelocity(x);
 float f=Mathf.Clamp(37*depth-10*v.y*Mathf.Clamp01(depth*8),0,39);
 rb.AddForceAtPosition(Vector3.up*(f*mass/points.Length),x);
 contact+=Mathf.Clamp01(depth*4);
 }
 if(contact<=0)return;

 // Resolve resistance along the keel. Unequal chine immersion still supplies
 // righting moment, without concentrating all surge drag on the low side.
 var forward=Vector3.ProjectOnPlane(transform.forward,Vector3.up).normalized;
 var side=Vector3.Cross(Vector3.up,forward);
 float scale=mass*Mathf.Clamp01(contact*.5f);
 var keel=transform.TransformPoint(0,-.94f,-.55f);
 float speed=Vector3.Dot(rb.GetPointVelocity(keel),forward);
 float drag=.24f+.014f*Mathf.Min(35,Mathf.Abs(speed));
 rb.AddForceAtPosition(-forward*(scale*drag*speed),keel);

 // Lateral resistance aft of the CG gives a restoring weathercock moment.
 // Rudder load is proportional to local flow and goes away at rest.
 void Crossflow(float station,float resistance,float helm){
  var point=transform.TransformPoint(0,-.86f,station);
  var flow=rb.GetPointVelocity(point);
  var normal=(side+forward*helm).normalized;
  float slip=Vector3.Dot(flow,normal);
  rb.AddForceAtPosition(-normal*(scale*resistance*Mathf.Clamp(slip,-5,5)),point);
 }
 Crossflow(.75f,1.1f,0);
 Crossflow(-2.85f,1.9f,.34f*craft.GetInputs().yaw);
 }

 // Downwash detaches its spray in Awake. Retain only this aircraft's water emitters.
 sealed class Spray {
  readonly ParticleSystem system;
  readonly float rate, distance, lifetime, size;
  public Spray(ParticleSystem p){
   system=p;
   rate=p.emission.rateOverTimeMultiplier;distance=p.emission.rateOverDistanceMultiplier;
   lifetime=p.main.startLifetimeMultiplier;size=p.main.startSizeMultiplier;
  }
  public void Apply(float calm){
   if(!system)return;
   var emission=system.emission;var main=system.main;
   float density=Mathf.Lerp(1f,.14f,calm);
   emission.rateOverTimeMultiplier=rate*density;
   emission.rateOverDistanceMultiplier=distance*density;
   main.startLifetimeMultiplier=lifetime*Mathf.Lerp(1f,.44f,calm);
   main.startSizeMultiplier=size*Mathf.Lerp(1f,.6f,calm);
  }
 }
 readonly System.Collections.Generic.List<Spray> spray=new System.Collections.Generic.List<Spray>();
 float calm;
 [HarmonyLib.HarmonyPatch(typeof(Downwash),"UpdateSystems")]
 static class FindSpray {
  static void Prefix(Unit ___aircraft,ParticleSystem[] ___waterSystems,bool hitWater){
   if(!hitWater||!___aircraft||!___aircraft.TryGetComponent<HullSupport>(out var hull)||___waterSystems==null)return;
   if(!hull.bound.Add(___waterSystems))return;
   foreach(var system in ___waterSystems){
    if(!system)continue;
    var item=new Spray(system);
    hull.spray.Add(item);
    item.Apply(hull.calm);
   }
   Debug.Log($"V19 water spray emitters={hull.spray.Count} calm={hull.calm}");
  }
 }
 readonly System.Collections.Generic.HashSet<ParticleSystem[]> bound=new System.Collections.Generic.HashSet<ParticleSystem[]>();
 void LateUpdate(){
  float target=0;
  if(wet>=2&&craft&&craft.rb&&!craft.disabled&&craft.LocalSim){
   float power=Mathf.InverseLerp(.07f,.42f,craft.GetInputs().throttle);
   float speed=Mathf.InverseLerp(1.5f,8f,craft.rb.linearVelocity.magnitude);
   target=1-Mathf.SmoothStep(0,1,Mathf.Max(power,speed));
  }
  float next=Mathf.MoveTowards(calm,target,Time.deltaTime*(target>calm?2f:4f));
  if(next==calm)return;
  calm=next;
  foreach(var p in spray)p.Apply(calm);
 }
 void OnDisable(){
  if(calm==0)return;
  foreach(var p in spray)p.Apply(0);
  calm=0;
 }
}
