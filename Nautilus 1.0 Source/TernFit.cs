using UnityEngine;
using HarmonyLib;
using System.Linq;
using System.Collections.Generic;

// Preserve the native part-to-damage-index bindings. Refit the colliders on
// the spawned instance, leaving the simulation's aerodynamic stations intact.
public sealed class TernFit:MonoBehaviour {
 // Miniature hitboxes cannot be used as inertial volumes when the native
 // distance-based LOD rebuilds articulated bodies. Keep merged flight physics.
 [HarmonyPatch(typeof(Aircraft),"CheckPhysicsLod")]
 static class Merged {
  static bool Prefix(Aircraft __instance)=>!__instance.TryGetComponent<TernFit>(out _);
 }
 // CheckRadarAlt and SetLocalSim also request articulated physics, bypassing
 // CheckPhysicsLod. Keep the whole scout on its single initialized body.
 [HarmonyPatch(typeof(Aircraft),"SetPhysicsMode")]
 static class SingleBody {
  static bool Prefix(Aircraft __instance,bool __0){
   if(__0||!__instance.definition)return true;
   var key=__instance.definition.jsonKey;
   return key!="v19_tern_01"&&key!="v19_tern_02";
  }
 }
 public float Damage {get;private set;}
 public void BindDamage(Aircraft f,TernModel visual,Tern owner){
  foreach(var part in f.partLookup){
   if(!part)continue;
   string id=part.name;
   int j=id.StartsWith("wing")||id.StartsWith("aileron")?(id.EndsWith("_L")?1:2):
         id.StartsWith("vstab")?(id.EndsWith("_L")?3:4):id=="tail"?5:0;
   float full=Mathf.Max(1,part.hitPoints);
   void Mark(float hp,bool detached){
    if(!owner||owner.Flight!=f)return;
    float loss=detached?1:Mathf.Clamp01(1-hp/full);
    Damage=Mathf.Max(Damage,loss);
    visual.PaintDamage(j,loss,detached);
    if(id=="tail"&&detached){visual.PaintDamage(3,1,true);visual.PaintDamage(4,1,true);}
    if(id=="nose"&&detached)visual.PaintDamage(6,1,true);
    if(part.transform==f.transform&&hp<=0&&f.IsServer&&!f.disabled){f.DisableUnit();return;}
    if(loss>=.6f&&owner.state==Tern.Mode.Patrol)owner.Command();
   }
   part.onApplyDamage+=hit=>Mark(hit.hitPoints,hit.detached);
   part.OnDetach+=p=>Mark(0,true);
  }
 }
 readonly List<Mesh> hulls=new List<Mesh>();
 void OnDestroy(){foreach(var m in hulls)if(m)Destroy(m);}
 public void Setup(Aircraft f,TernModel model){
  StartCoroutine(Refit(f));
  var station=f.weaponStations.FirstOrDefault(w=>w.Weapons.Any(v=>v is Gun));
  if(station==null)return;
  var guns=station.Weapons.OfType<Gun>().ToArray();
  foreach(var extra in guns.Skip(1)){station.Weapons.Remove(extra);extra.enabled=false;}
  var g=guns[0];var settings=Traverse.Create(g);
  settings.Field("ejectionTransform").SetValue(null);
  var exit=new GameObject("Tern rotary muzzle").transform;
  exit.SetParent(transform,false);exit.localPosition=new Vector3(.084f,-.041f,3.6f);
  settings.Field("recoilTransform").SetValue(null);
  settings.Field("muzzles").SetValue(new[]{exit});
  settings.Field("fireRate").SetValue(2400f);settings.Field("fireInterval").SetValue(.025f);
  settings.Field("spinTransform").SetValue(model.Barrel);settings.Field("spinRate").SetValue(2400f);
  settings.Field("magazineCapacity").SetValue(1000);settings.Field("bulletsLoaded").SetValue(1000);
  settings.Field("magazines").SetValue(0);settings.Field("maxMagazines").SetValue(0);
  g.ammo=station.Ammo=station.FullAmmo=1000;
 }
 System.Collections.IEnumerator Refit(Aircraft f){
  yield return new WaitForSeconds(.68f);
  if(!f||f.disabled)yield break;
  var rb=f.rb;
  var com=rb.centerOfMass;var inertia=rb.inertiaTensor;var basis=rb.inertiaTensorRotation;
  foreach(var col in f.GetComponentsInChildren<Collider>(true)){
   if(col.isTrigger)continue;
   float d=col.name.EndsWith("_L")?-1:1;
   var p=Vector3.zero;var size=new Vector3(.25f,.2f,.53f);
   float roll=0;
   switch(col.name){
    case "nose":p.z=.397f;size=new Vector3(.22f,.18f,.365f);break;
    case "tail":p.z=-.418f;size=new Vector3(.18f,.16f,.39f);break;
    case "vstab_R":case "vstab_L":p=new Vector3(d*.111f,.105f,-.48f);size=new Vector3(.018f,.164f,.118f);roll=-32*d;break;
    case "canard_L":case "canard_R":p=new Vector3(d*.132f,0,.193f);size=new Vector3(.039f,.046f,.155f);break;
    case "wingRoot_L":case "wingRoot_R":p=new Vector3(d*.32f,.025f,.164f);size=new Vector3(.361f,.043f,.178f);roll=d*8;break;
    case "wing_L":case "wing_R":p=new Vector3(d*.701f,.016f,.143f);size=new Vector3(.401f,.032f,.127f);roll=-11*d;break;
    case "aileron_L":case "aileron_R":p=new Vector3(d*.612f,.032f,.083f);size=new Vector3(.217f,.02f,.04f);roll=-11*d;break;
    case "engine":p.z=-.42f;break;
    case "droneBrain":p.z=.31f;break;
    default:if(col.name.StartsWith("gear"))col.enabled=false;if(col.transform!=transform)continue;break;
   }
   Vector3 Local(Vector3 v)=>col.transform.InverseTransformPoint(transform.TransformPoint(v));
   if(col is MeshCollider mc){
    var mesh=new Mesh{name="Tern "+col.name};
    var verts=new Vector3[8];var q=Quaternion.Euler(0,0,roll);
    for(int k=0;k<8;k++)verts[k]=Local(p+q*Vector3.Scale(size,new Vector3((k&1)-.5f,((k>>1)&1)-.5f,((k>>2)&1)-.5f)));
    mesh.vertices=verts;mesh.triangles=new[]{0,2,1,1,2,3,4,5,6,5,7,6,0,1,4,1,5,4,2,6,3,3,6,7,0,4,2,2,4,6,1,3,5,3,7,5};
    mesh.RecalculateBounds();hulls.Add(mesh);mc.sharedMesh=mesh;
   }else if(col is CapsuleCollider cap){cap.center=Local(p);cap.radius=.072f;cap.height=.35f;}
   else if(col is BoxCollider box){box.center=Local(p);box.size=new Vector3(.069f,.081f,.113f);}
  }
  rb.automaticInertiaTensor=false;rb.automaticCenterOfMass=false;rb.centerOfMass=com;rb.inertiaTensorRotation=basis;rb.inertiaTensor=inertia;
 }
}





