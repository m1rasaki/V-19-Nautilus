using System;
using System.Linq;
using UnityEngine;
using HarmonyLib;
using System.Collections.Generic;
[HarmonyPatch(typeof(LiveryBehaviour),"SetKey")]
internal static class NautilusPaint {
 static readonly Texture2D[] stock=new Texture2D[2];
 static bool Prefix(LiveryBehaviour __instance,LiveryKey key){
  var aircraft=__instance.GetComponent<Aircraft>();
  if(!aircraft||!aircraft.definition||aircraft.definition.jsonKey!="v19_nautilus"||key.Type!=LiveryKey.KeyType.Builtin)return true;
  int id=key.Index;if(id<0||id>1)return true;
  if(id!=0&&!stock[id]){
   var tex=new Texture2D(2,2,TextureFormat.RGBA32,false);
   using(var stream=typeof(NautilusPaint).Assembly.GetManifestResourceStream("V19.BDF"))
   using(var buffer=new System.IO.MemoryStream()){
    stream.CopyTo(buffer);tex.LoadImage(buffer.ToArray(),true);
   }
   tex.wrapMode=TextureWrapMode.Clamp;tex.name="BDF Grey";stock[id]=tex;
  }
  var props=new MaterialPropertyBlock();
  int n=0;
  foreach(var r in V19Gear.Panels(aircraft)){
   if(!r||!r.sharedMaterial)continue;
   if(r.name=="V19_Tooling"&&(r.sharedMaterial.name.Contains("Plating")||r.sharedMaterial.name.Contains("Fold"))){
    props.Clear();r.GetPropertyBlock(props);
    Color c=r.sharedMaterial.GetColor("_BaseColor");
    if(id==1){float value=c.grayscale*1.16f+.029f;c=new Color(value,value*1.035f,value*1.075f,1);}
    props.SetColor("_BaseColor",c);r.SetPropertyBlock(props);continue;
   }
   if(r.name!="V19_Skin")continue;
   props.Clear();
   r.GetPropertyBlock(props);
   var tex=id==0?r.sharedMaterial.GetTexture("_BaseMap"):stock[id];
   if(tex){props.SetTexture("_BaseMap",tex);r.SetPropertyBlock(props);n++;}
  }
  Debug.Log($"Nautilus paint {id} panels={n}");return false;
 }
}
public sealed class V19Gear:MonoBehaviour {
 static readonly AccessTools.FieldRef<LandingGear,float> compression=AccessTools.FieldRefAccess<LandingGear,float>("compressionDistance"),speed=AccessTools.FieldRefAccess<LandingGear,float>("wheelSpeed"),steering=AccessTools.FieldRefAccess<LandingGear,float>("steeringAngle"),degrees=AccessTools.FieldRefAccess<LandingGear,float>("foldDegrees");
 static readonly AccessTools.FieldRef<LandingGear,Transform> hinge=AccessTools.FieldRefAccess<LandingGear,Transform>("gearHinge");
 static readonly AccessTools.FieldRef<LandingGear,List<LandingGear.GearDoor>> doors=AccessTools.FieldRefAccess<LandingGear,List<LandingGear.GearDoor>>("gearDoors");
 sealed class Link{
  public Transform t;public Quaternion rest;public Vector3 pos;public string id;
 }
 sealed class Leg{
  public LandingGear native;public Link[] parts;public bool front;public float roll;
  public float door,fold;
  public void Break(LandingGear g){foreach(var l in parts)if(l.t&&l.id[1]!='D')l.t.gameObject.SetActive(false);}
 }
 readonly List<Leg> legs=new List<Leg>();
 public static Renderer[] Panels(Aircraft a)=>(Renderer[])AccessTools.Field(typeof(Aircraft),"exteriorRenderers").GetValue(a);
 void Start(){
  var a=GetComponent<Aircraft>();
  var nodes=Panels(a).Where(r=>r).Select(r=>r.transform).ToArray();
  var all=a.partLookup.Where(p=>p).SelectMany(p=>p.GetComponentsInChildren<LandingGear>(true)).Concat(GetComponentsInChildren<LandingGear>(true)).Distinct();
  foreach(var g in all){
   var h=hinge(g);var name=h.name;var i=name.Substring(name.Length-1);
   if(i!="R"&&i!="L"&&i!="F"){Debug.LogWarning("V19 unknown gear "+name);continue;}
   var leg=new Leg{native=g,front=i=="F",parts=nodes.Where(t=>t.name.StartsWith("V19_Gear"+i)).Select(t=>new Link{t=t,pos=t.localPosition,rest=t.localRotation,id=t.name.Substring(8)}).ToArray()};
   g.onGearBreak+=leg.Break;legs.Add(leg);Debug.Log("V19 landing "+name+" links="+leg.parts.Length+" doors="+doors(g).Count);
  }
 }
 void OnDestroy(){foreach(var l in legs)if(l.native)l.native.onGearBreak-=l.Break;}
 public string State()=>string.Join("/",legs.Select(l=>$"{l.door:F2},{l.fold:F2},{compression(l.native):F2}"));
 void LateUpdate(){
  foreach(var leg in legs){
   var g=leg.native;if(!g||!hinge(g))continue;
   var h=hinge(g);
   float fold=Mathf.Clamp01(Vector3.Angle(h.forward,h.parent.forward)/Mathf.Abs(degrees(g)));
   float door=1f;
   foreach(var d in doors(g)){
    if(!d.transform)continue;
    float span=Quaternion.Angle(Quaternion.Euler(d.closedAngle),Quaternion.Euler(d.openAngle));
    if(span<.1f)continue;
    door=Mathf.Clamp01(Quaternion.Angle(Quaternion.Euler(d.closedAngle),d.transform.localRotation)/span);break;
   }
   if(fold<.999f)door=1f;
   leg.fold=fold;leg.door=door;
   leg.roll=Mathf.Repeat(leg.roll+speed(g)*Time.deltaTime*Mathf.Rad2Deg/(leg.front?.23f:.34f),360f);
   foreach(var l in leg.parts){
    if(!l.t)continue;
    if(l.id[1]=='D'){
     l.t.localRotation=l.rest*Quaternion.AngleAxis((l.id[2]=='R'?1f:-1f)*(leg.front?96f:122f)*door,new Vector3(0,leg.front?.189f:0,1));continue;
    }
    var rot=l.rest*Quaternion.AngleAxis((leg.front?90:-90)*fold,Vector3.right);
    if(l.id[1]!='S'){
     float comp=Mathf.Clamp(compression(g),0,leg.front?.28f:.171f)*(1-fold);
     l.t.localPosition=l.pos+rot*Vector3.up*comp;
     if(leg.front&&fold<.01f)rot*=Quaternion.AngleAxis(Mathf.Clamp(steering(g),-12,12),Vector3.up);
     if(l.id[1]=='W'){
      var offset=Vector3.down*(leg.front?1.059f:.82f);
      var spin=Quaternion.AngleAxis(leg.roll,Vector3.right);
      l.t.localPosition+=rot*(offset-spin*offset);rot*=spin;
     }
    }
    l.t.localRotation=rot;
   }
  }
 }
}
[HarmonyPatch(typeof(PylonIndicator),"Start")]
internal static class DorsalIndicator {
 static void Prefix(PylonIndicator __instance){
  GameManager.GetLocalAircraft(out var a);
  if(!a||!a.definition||a.definition.jsonKey!="v19_nautilus")return;
  var field=AccessTools.Field(typeof(PylonIndicator),"pylonElementSets");
  var src=(Array)field.GetValue(__instance);if(src==null||src.Length>9)return;
  var elem=src.GetType().GetElementType();var dst=Array.CreateInstance(elem,10);Array.Copy(src,dst,src.Length);
  for(int i=src.Length;i<dst.Length;i++){
   var slot=Activator.CreateInstance(elem,true);
   foreach(var n in new[]{"pylonImages","pylonTexts"}){
    var prop=AccessTools.Field(elem,n);prop.SetValue(slot,Array.CreateInstance(prop.FieldType.GetElementType(),0));
   }
   dst.SetValue(slot,i);
  }
  Instruments.Fit(__instance,a,dst);
  field.SetValue(__instance,dst);Debug.Log($"V19 stations {src.Length}->{dst.Length}");
 }
}

public sealed class V19Cassette:MonoBehaviour {
 Aircraft aircraft;
 MissileLauncher bay;
 Transform[] lids;
 readonly float[] closeAt=new float[6];
 void Awake(){aircraft=GetComponent<Aircraft>();}
 static bool Compact(WeaponStation station){
  return station.Weapons.Count==1&&station.Weapons[0] is MissileLauncher l&&l&&l.transform.Find("V19_Cell0");
 }
 // Native LaunchMount consumes one weapon index per shot. This single
 // launcher owns six cells and advances currentCell independently.
 [HarmonyPatch(typeof(WeaponStation),"LaunchMount")]
 class SelectBay{
  static void Prefix(WeaponStation __instance,ref int ___weaponIndex){
   if(Compact(__instance)&&__instance.Ammo>0)___weaponIndex=0;
  }
 }
 bool Bind(){
  if(bay&&bay.isActiveAndEnabled)return true;
  if(!aircraft||aircraft.weaponStations==null)return false;
  foreach(var station in aircraft.weaponStations){
   if(station==null||!Compact(station))continue;
   bay=(MissileLauncher)station.Weapons[0];
   lids=bay.GetComponentsInChildren<Transform>(true).Where(t=>t.name.StartsWith("V19_Lid")).ToArray();
   Array.Clear(closeAt,0,6);
   return true;
  }
  return false;
 }
 void LateUpdate(){
  if(!bay||lids==null)return;
  foreach(var t in lids){
   if(!t)continue;
   int i=t.name[t.name.Length-1]-'0';
   if(i<0||i>=6)continue;
   var q=Time.time<closeAt[i]?Quaternion.Euler(0,0,i%2==0?106:-106):Quaternion.identity;
   t.localRotation=Quaternion.RotateTowards(t.localRotation,q,Time.deltaTime*460);
  }
 }
 // Match the actual emitted cell in this aircraft. Never modify the shared definition.
 [HarmonyPatch(typeof(Spawner),"SpawnMissile",new Type[]{typeof(MissileDefinition),typeof(Vector3),typeof(Quaternion),typeof(Vector3),typeof(Unit),typeof(Unit)})]
 class CompactRound{
  static void Postfix(Missile __result,MissileDefinition missile,Vector3 launchPosition,Unit owner){
   if(!owner||!__result)return;
   var unit=owner.GetComponent<V19Cassette>();
   if(!unit||!unit.Bind()||unit.bay.missile!=missile)return;
   for(int i=0;i<6;i++){
    var exit=unit.bay.transform.Find("V19_Cell"+i);
    if(!exit||(exit.position-launchPosition).sqrMagnitude>.0001f)continue;
    __result.transform.localScale*=.4f;
    unit.closeAt[i]=Time.time+.85f;
    foreach(var lid in unit.lids)if(lid.name=="V19_Lid"+i)lid.localRotation=Quaternion.Euler(0,0,i%2==0?106:-106);
    Debug.Log($"V19 Compact cell={i} scale={__result.transform.localScale} original={missile.unitPrefab.transform.localScale} lids={unit.lids.Length}");
    break;
   }
  }
 }
}
