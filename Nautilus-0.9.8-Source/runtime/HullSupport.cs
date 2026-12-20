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
 foreach(var pt in points){
 var x=transform.TransformPoint(pt);
 if(!WaterManager.IsUnderWater(x,out var depth))continue;
 wet++;
 var v=rb.GetPointVelocity(x);
 float f=Mathf.Clamp(37*depth-10*v.y*Mathf.Clamp01(depth*8),0,39);
 var force=Vector3.up*f-Vector3.ProjectOnPlane(v,Vector3.up)*Mathf.Clamp01(depth*4)*.55f;
 rb.AddForceAtPosition(force*(mass/points.Length),x);
 }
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
