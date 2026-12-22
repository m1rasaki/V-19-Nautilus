using NuclearOption.Networking;
using UnityEngine;
using System.Linq;
using UnityEngine.InputSystem;
using HarmonyLib;
using Object=UnityEngine.Object;

public class TernBay:MonoBehaviour {
 public const string Mixed="v19_tern1_ram2", Pair="v19_tern2";
 public static WeaponMount Make(WeaponMount source,bool twin){
  TernIdentity.Register();
  string key=twin?Pair:Mixed;
  if(Encyclopedia.WeaponLookup.TryGetValue(key,out var existing))return existing;
  var m=Instantiate(source);
  m.name=m.jsonKey=key;m.mountName=twin?"Tern scout pair":"Tern + RAM-45 x2";
  m.description="Alt+1 / Alt+2 launch or recall. Service on recovery.";
  var holder=new GameObject(key+" template");holder.SetActive(false);DontDestroyOnLoad(holder);
  var pf=m.prefab=Instantiate(source.prefab,holder.transform);
  pf.name=key;
  var launcher=pf.GetComponent<MissileLauncher>();
  m.ammo=twin?0:2;
  m.emptyMass=160+(twin?44:22);m.mass=m.emptyMass+m.ammo*(source.mass-source.emptyMass)/6;
  if(twin)DestroyImmediate(launcher);
  else{
   launcher.ammo=2;
   AccessTools.Field(typeof(MissileLauncher),"launchTransforms").SetValue(launcher,new[]{pf.transform.Find("V19_Cell1"),pf.transform.Find("V19_Cell5")});
  }
  var index=Encyclopedia.i.IndexLookup;
  ((INetworkDefinition)m).LookupIndex=index.Count;index.Add(m);
  Encyclopedia.WeaponLookup.Add(key,m);Encyclopedia.i.weaponMounts.Add(m);
  return m;
 }
 Aircraft ship; Transform socket;
 public Tern[] slots;
 void Start(){ship=GetComponent<Aircraft>();}
 void Update(){
  if(!ship||ship.disabled){Clear();return;}
  var set=ship.weaponManager.hardpointSets.Last();
  var key=set.mount.WeaponMount?.jsonKey;
  var rack=set.hardpoints[0].transform;
  if(socket&&(!socket.gameObject.activeInHierarchy||!socket.name.StartsWith(key??"none")))Clear();
  if(key!=Mixed&&key!=Pair)return;
  if(!socket){
   socket=rack.GetComponentsInChildren<Transform>().FirstOrDefault(t=>t.name.StartsWith(key));
   if(!socket)return;
   bool twin=key==Pair;
   foreach(var r in socket.GetComponentsInChildren<MeshRenderer>()){
    if(!twin&&(r.name=="V19_Lid1"||r.name=="V19_Lid5"))continue;
    r.enabled=false;
   }
   Tern.Part(socket,"Base",0,.26f,0,1.1f,.07f,1.66f,Tern.Navy);
   foreach(int i in new[]{-1,0,1})Tern.Part(socket,"Rail",i*.49f,.416f,0,.04f,.25f,1.65f,Tern.Blue);
   foreach(int i in new[]{-1,1})Tern.Part(socket,"End",0,.416f,i*.794f,1.04f,.25f,.06f,Tern.Blue);
   if(!twin)Tern.Part(socket,"Magazine",.245f,.396f,0,.444f,.26f,1.52f,Tern.Blue);
   slots=new Tern[twin?2:1];
   for(int i=0;i<slots.Length;i++)slots[i]=Tern.Create(ship,socket,i==0?-1:1);
  }
  var k=Keyboard.current;
  if(k!=null&&GameManager.IsLocalAircraft(ship)&&(k.leftAltKey.isPressed||k.rightAltKey.isPressed)){
   if(k.digit1Key.wasPressedThisFrame)slots[0]?.Command();
   if(slots.Length>1&&k.digit2Key.wasPressedThisFrame)slots[1]?.Command();
  }
 }
 void OnGUI(){
  if(slots==null||!ship||!GameManager.IsLocalAircraft(ship)||Application.isBatchMode)return;
  for(int i=0;i<slots.Length;i++){
   var s=slots[i];if(!s)continue;
   GUI.Box(new Rect(16,Screen.height-145+26*i,360,25),$"ALT {i+1}   TERN   {s.state}   {s.fuel/12:F0}%   {s.rounds} RD   {s.Tracks} TRK {s.Warning}");
  }
 }
 void Clear(){if(slots!=null)foreach(var s in slots)if(s)s.CarrierGone();slots=null;socket=null;}
 void OnDestroy()=>Clear();
}
[DefaultExecutionOrder(29000)]
public class Tern:MonoBehaviour {
 public enum Mode {Stowed,Opening,Lift,Patrol,Return,Dock,Service,Lost,Capture,Queued,Boost,Final}
 public Mode state;
 public float fuel=1200; public int rounds=1000;
 public static Color Navy=new Color32(31,43,61,255),Blue=new Color32(85,108,137,255);
 static Color white=new Color32(193,198,201,255),orange=new Color32(255,104,12,255);
 static readonly System.Collections.Generic.Dictionary<Color,Material> paint=new System.Collections.Generic.Dictionary<Color,Material>();
 public static Transform Part(Transform p,string name,float x,float y,float z,float w,float h,float l,Color c,bool oval=false){
  var g=GameObject.CreatePrimitive(oval?PrimitiveType.Sphere:PrimitiveType.Cube);
  var col=g.GetComponent<Collider>();col.enabled=false;Destroy(col);
  g.name=name;var t=g.transform;t.SetParent(p,false);t.localPosition=new Vector3(x,y,z);t.localScale=new Vector3(w,h,l);
  if(!paint.TryGetValue(c,out var mat)||!mat){mat=new Material(Shader.Find("Universal Render Pipeline/Lit"));mat.SetColor("_BaseColor",c);paint[c]=mat;}
  g.GetComponent<Renderer>().sharedMaterial=mat;return t;
 }
 Aircraft ship; Transform socket,lid;int side;Vector3 home;float age,spread;
 TernModel model;
 TernAudio sound;
 public static Tern Create(Aircraft a,Transform rack,int side){
  var s=new GameObject("Tern").AddComponent<Tern>();s.ship=a;s.socket=rack;s.side=side;
  s.home=new Vector3(side*.245f,.41f,0);var t=s.transform;t.SetParent(rack,false);t.localPosition=s.home;
  s.lid=new GameObject("Scout hatch").transform;s.lid.SetParent(rack,false);s.lid.localPosition=new Vector3(side*.47f,.555f,0);
  Part(s.lid,"Cover",-side*.225f,0,0,.443f,.024f,1.52f,Blue);
  for(int j=-1;j<=1;j++){
   Part(s.lid,"Skin",-side*.225f,.013f,j*.495f,.426f,.004f,.489f,j==0?Blue:new Color32(77,97,126,255));
   Part(s.lid,"Knuckle",0,0,j*.51f,.044f,.039f,.139f,Navy);
   Part(s.lid,"Latch",-side*.418f,.016f,j*.495f,.021f,.007f,.048f,orange);
  }
  foreach(int j in new[]{-1,1}){
   Part(rack,"Saddle",side*.245f,.308f,j*.375f,.278f,.024f,.076f,Navy);
   Part(rack,"Runner",side*.245f+j*.2f,.31f,0,.022f,.03f,1.44f,Blue);
  }
  s.AssembleLift();s.model=new TernModel(t);s.sound=new TernAudio(t);s.Fold(0);return s;
 }
 TargetDetector eye;
 int contacts;
 public string Warning=>Flight&&Flight.GetComponent<TernFit>().Damage>0?"DMG":(state==Mode.Stowed||state==Mode.Capture)&&ship&&socket&&!BayClear()?(ship.rb.linearVelocity.magnitude>=215?"SLOW":"LEVEL"):""; public int Contacts=>contacts;public int Tracks=>state==Mode.Patrol&&eye?eye.detectedTargets.Count:0;
 static int sortie;
 public Aircraft Flight {get;private set;}
 float initialFuel,atSpawn;
 void Deploy(){
  var def=(AircraftDefinition)Encyclopedia.Lookup["UCAV1"];
  var wm=def.unitPrefab.GetComponentInChildren<WeaponManager>(true);
  var clean=new NuclearOption.SavedMission.Loadout(Enumerable.Repeat(NuclearOption.SavedMission.Loadout.Mount.Empty,wm.hardpointSets.Length).ToList());
  clean.mounts[0]=NuclearOption.SavedMission.Loadout.Mount.FromWeaponMountSafe(Encyclopedia.WeaponLookup["Gunpod12.7mm"]);
  var sp=Object.FindFirstObjectByType<Spawner>();
  atSpawn=fuel;
  Flight=TernIdentity.Spawn(side,d=>sp.SpawnAircraft(null,d.unitPrefab,clean,atSpawn/1200,new LiveryKey(0),transform.position.ToGlobalPosition(),transform.rotation,motion.Velocity,null,launchHQ,d.unitName+" / "+(++sortie),1,.5f));
  if(!Flight){Lose();return;}
  sound.Handoff(Flight);
  model.Power(Vector3.zero);
  Debug.Log($"TERN HANDOFF {side} dt={age:F2} v={motion.Velocity.magnitude:F2} native={Flight.rb.linearVelocity.magnitude:F2} alt={transform.position.GlobalY()-launchY:F1} id={Flight.definition.jsonKey} name={Flight.unitName}");
  foreach(var r in Flight.GetComponentsInChildren<Renderer>(true))if(r is MeshRenderer||r is SkinnedMeshRenderer)r.forceRenderingOff=true;
  var fit=Flight.gameObject.AddComponent<TernFit>();fit.Setup(Flight,model);fit.BindDamage(Flight,model,this);
  eye=Flight.GetComponentsInChildren<TargetDetector>(true).First(d=>!(d is Radar));
  var e=Traverse.Create(eye);
  e.Field("visualRange").SetValue(9000f);e.Field("magnification").SetValue(1.8f);
  e.Field("scanner").SetValue(Flight.transform);eye.onDetectTarget+=Detected;
  corner=0;initialFuel=0;
  Go(Mode.Patrol);
 }
 void Detected(Unit u){if(u&&Flight&&u.NetworkHQ&&u.NetworkHQ!=Flight.NetworkHQ){contacts++;}}
 void Release(){
  if(eye)eye.onDetectTarget-=Detected;
  if(Flight)Destroy(Flight.gameObject);
  Flight=null;eye=null;
 }
 void OnDestroy(){Release();}
 void LateUpdate(){
  sound?.Tick(this);
  if(spread>0||state==Mode.Lift)model.Fan();
  if(Flight)transform.SetPositionAndRotation(Flight.transform.position,Flight.transform.rotation);
 }
 static readonly System.Reflection.FieldInfo idle=AccessTools.Field(typeof(AIPilotCombatModes),"timeWithoutTarget");
 static readonly System.Reflection.FieldInfo waypoint=AccessTools.Field(typeof(AIPilotCombatModes),"destination");
 int corner;
 void Guide(){
  if(!(Flight.pilots[0].currentState is AIPilotCombatModes ai))return;
  idle.SetValue(ai,0f);
  var target=independent?station.ToLocalPosition():socket.position+Vector3.up*220+ship.rb.linearVelocity*5;
  if(state==Mode.Patrol){
   if(Traverse.Create(ai).Field("currentTarget").GetValue<Unit>())return;
   float angle=corner*1.5707963f;
   target+=new Vector3(side*1450*Mathf.Sin(angle),0,1450*Mathf.Cos(angle));
   if((target-Flight.transform.position).sqrMagnitude<450*450)corner++;
  }
  waypoint.SetValue(ai,target.ToGlobalPosition());
 }
 void Fold(float v){spread=v;model.Fold(v);}
 public readonly TernTransit motion=new TernTransit();
 public float Span=>spread;
 public float Extension=>rail;
 public float Age=>age;
 const float Height=.98f;
 const float Gate=6;
 float rail,stable; Vector3 seating,deckVelocity,feedForward,latchThrust;
 bool abort;
 Transform tray;
 // Two banks of crossed, fixed-length links. Rollers slide fore and aft
 // in the rails, so the lift can fit into the shallow well at full closure.
 readonly Transform[] links=new Transform[8],pivots=new Transform[4],rollers=new Transform[6];
 const float LinkLength=.539f;
 TernBay bay;
 bool reserved;
 bool Occupied=>reserved||state==Mode.Opening||state==Mode.Lift||state==Mode.Final||state==Mode.Dock||(state==Mode.Boost&&age<2.6f);
 bool Free=>bay&&bay.slots!=null&&!bay.slots.Any(s=>s&&s!=this&&s.Occupied);
 void AssembleLift(){
  bay=ship.GetComponent<TernBay>();
  tray=new GameObject("Lift cradle").transform;tray.SetParent(socket,false);
  var alloy=new Color32(128,139,145,255);
  var steel=new Color32(65,77,85,255);
  foreach(int i in new[]{-1,1}){
   Part(tray,"Runner",i*.12f,-.113f,0,.027f,.019f,.577f,Navy);
   Part(tray,"Track",i*.134f,-.113f,0,.002f,.007f,.553f,alloy);
   Part(tray,"Yoke",0,-.112f,i*.215f,.262f,.021f,.046f,steel);
   Part(tray,"Shoe",0,i==1?-.102f:-.084f,i*.215f,.088f,i==1?.014f:.045f,.041f,Navy,true);
   foreach(int k in new[]{-1,1}){
    Part(tray,"Stop",k*.12f,-.111f,i*.279f,.031f,.026f,.016f,steel);
    Part(tray,"Stripe",k*.12f,-.098f,i*.277f,.028f,.003f,.008f,orange);
   }
   Part(socket,"Lower track",home.x+i*.12f,home.y-.114f,0,.029f,.011f,.56f,steel);
  }
  for(int k=0;k<8;k++){
   links[k]=Part(socket,"Lift link",0,0,0,.011f,.018f,LinkLength,k%2==0?alloy:steel);
   if(k<4)pivots[k]=Part(socket,"Lift journal",0,0,0,.047f,.034f,.034f,Navy,true);
   if(k<6)rollers[k]=Part(socket,"Slider axle",0,0,0,.26f,.012f,.012f,alloy);
  }
  Extend(0);
 }
 void Extend(float value){
  rail=value;
  tray.localPosition=home+Vector3.up*value;
  var basePos=home-Vector3.up*.118f;
  float rise=(value+.008f)*.5f;
  float run=Mathf.Sqrt(LinkLength*LinkLength-rise*rise);
  float tilt=Mathf.Atan2(rise,run)*Mathf.Rad2Deg;
  for(int k=0;k<8;k++){
   float sideSign=(k/2)%2==0?-1:1;
   float cross=k%2==0?-1:1;
   float level=(k/4+.5f)*rise;
   links[k].localPosition=basePos+new Vector3(sideSign*.119f+cross*.006f,level,0);
   links[k].localRotation=Quaternion.Euler(tilt*cross,0,0);
   if(k%2==0)pivots[k/2].localPosition=basePos+new Vector3(sideSign*.119f,level,0);
   if(k<6)rollers[k].localPosition=basePos+new Vector3(0,(k/2)*rise,cross*run*.5f);
  }
 }

 void Go(Mode m){if(m!=Mode.Capture)reserved=false;state=m;age=stable=0;Debug.Log($"TERN {side} {m} fuel={fuel:F1} rounds={rounds}");}
 Vector3 Bed=>socket.TransformPoint(home);
 Vector3 Pad=>Bed+socket.up*Height;
 bool BayClear()=>socket&&socket.up.y>.967f&&ship.rb.angularVelocity.magnitude<.34f&&
   ship.rb.linearVelocity.magnitude<215&&Mathf.Abs(ship.rb.linearVelocity.y)<21&&!WaterManager.IsUnderWater(Bed,out _);
 public void Command(){
  if(independent)return;
  if(state==Mode.Stowed&&BayClear())Go(Free?Mode.Opening:Mode.Queued);
  else if(state==Mode.Queued)Go(Mode.Stowed);
  else if(state==Mode.Patrol&&Flight&&!Flight.disabled)Go(Mode.Return);
 }
 void Lose(){
  if(eye)eye.onDetectTarget-=Detected;
  if(Flight)Destroy(Flight.gameObject,6f);Flight=null;eye=null;
  foreach(var r in GetComponentsInChildren<Renderer>())r.enabled=false;
  Go(Mode.Lost);
 }
 void Boost(float dt){
   motion.Depart(transform.position,side,age,dt);
   float climb=transform.position.GlobalY()-launchY;
   if(age>2.6f&&motion.AirSpeed>=134&&climb>35&&spread==1){
    Deploy();
    return;
   }
   transform.SetPositionAndRotation(transform.position+motion.Velocity*dt,motion.Attitude);
   model.Power(transform.InverseTransformDirection(motion.Jets));
   fuel-=dt*(1+motion.Jets.magnitude*.085f);
   if(fuel<=0||WaterManager.IsUnderWater(transform.position,out _))Lose();
   return;
  }
 bool independent,goAround;
 FactionHQ launchHQ;
 float launchY;
 GlobalPosition station;
 public void CarrierGone(){
  if(independent)return;
  if(state!=Mode.Boost&&!Flight){Destroy(gameObject);return;}
  independent=true;
  station=(transform.position+Vector3.up*220).ToGlobalPosition();
  if(state==Mode.Boost)return;
  goAround=state==Mode.Capture||state==Mode.Final;
  if(goAround){
   motion.Start(Flight.rb.linearVelocity,Flight.rb.rotation);
   sound.ResumeFlight();
  }
  Go(Mode.Patrol);
 }
 void FixedUpdate(){
  if(!independent&&(!ship||!socket||ship.disabled))CarrierGone();
  if(independent){
   if(state==Mode.Boost){age+=Time.fixedDeltaTime;Boost(Time.fixedDeltaTime);return;}
   if(!Flight||Flight.disabled){Lose();Destroy(gameObject);return;}
   age+=Time.fixedDeltaTime;
   if(goAround){
    var bodyOut=Flight.rb;
    motion.Velocity=bodyOut.linearVelocity;
    motion.Depart(bodyOut.position,side,age,Time.fixedDeltaTime);
    motion.FlyApproach(bodyOut,Time.fixedDeltaTime);
    model.Power(transform.InverseTransformDirection(motion.Jets));
    if(age>2.6f&&motion.AirSpeed>=134){goAround=false;model.Power(Vector3.zero);}
   }
   if(Flight.GetFuelQuantity()>0)Guide();
   return;
  }
  if(!ship||!socket||ship.disabled)return;
  float dt=Time.fixedDeltaTime;age+=dt;
  feedForward=Vector3.Lerp(feedForward,Vector3.ClampMagnitude((ship.rb.linearVelocity-deckVelocity)/dt,6),dt*5);
  deckVelocity=ship.rb.linearVelocity;
  bool open=state==Mode.Opening||state==Mode.Lift||state==Mode.Dock||state==Mode.Final||rail>.001f;
  lid.localRotation=Quaternion.RotateTowards(lid.localRotation,Quaternion.Euler(0,0,open?-side*105:0),240*dt);
  if(state!=Mode.Lift&&state!=Mode.Dock&&state!=Mode.Final&&rail>0)Extend(Mathf.MoveTowards(rail,0,dt*.76f));
  if(state==Mode.Stowed||state==Mode.Lost)return;
  if(state==Mode.Queued){if(!BayClear())Go(Mode.Stowed);else if(Free)Go(Mode.Opening);return;}
  if(state==Mode.Service){fuel=Mathf.Min(1200,fuel+60*dt);rounds=Mathf.Min(1000,rounds+3);if(fuel>=1200&&rounds>=1000&&age>=8){model.Restore();Go(Mode.Stowed);}return;}
  if(state==Mode.Opening){if(!BayClear()){Go(Mode.Stowed);return;}if(age>.55f){abort=false;Go(Mode.Lift);}return;}
  // Wings are locked inside the well. The carrier supports the aircraft until
  // the cradle is fully raised, both hinges are open and the jets are spooled.
  if(state==Mode.Lift||state==Mode.Dock){
   bool launch=state==Mode.Lift;
   if(launch&&!BayClear()){abort=true;latchThrust=seating=Vector3.zero;Go(Mode.Dock);return;}
   if(launch){
    Extend(Height*Mathf.SmoothStep(0,1,age/1.45f));
    Fold(Mathf.SmoothStep(0,1,(age-1.46f)/1.05f));
    model.Power(Vector3.up*Mathf.SmoothStep(0,10,(age-1.75f)/.92f));
    transform.localPosition=home+Vector3.up*rail;
    if(age>=2.72f){
     launchHQ=ship.NetworkHQ;launchY=Bed.GlobalY();
     motion.Start(ship.rb.GetPointVelocity(Pad),socket.rotation);
     transform.SetParent(Datum.origin,true);
     ship.weaponManager.hardpointSets.Last().hardpoints[0].ModifyMass(-22);
     Debug.Log($"TERN OUT {side} v={motion.Velocity.magnitude:F2} deck={ship.rb.GetPointVelocity(Pad).magnitude:F2} wing={spread:F2}");
     Go(Mode.Boost);
    }
   }else{
    model.Power(latchThrust*Mathf.SmoothStep(1,0,age/.43f));
    if(spread>0){Fold(Mathf.MoveTowards(spread,0,dt/.99f));}
    else if(rail>0)Extend(Mathf.MoveTowards(rail,0,dt*.68f));
    else{Go(abort?Mode.Stowed:Mode.Service);return;}
    transform.localPosition=home+Vector3.up*rail+seating*Mathf.SmoothStep(1,0,age/.23f);
   }
   return;
  }
  if(state==Mode.Boost){Boost(dt);return;}
  if(!Flight||Flight.disabled){Lose();return;}
  float kg=Flight.GetFuelQuantity();
  if(initialFuel<=0&&kg>0)initialFuel=kg;
  if(initialFuel>0)fuel=atSpawn*Mathf.Clamp01(kg/initialFuel);
  Guide(); rounds=Flight.weaponStations.Sum(w=>w.Ammo);
  if(state==Mode.Patrol){if(fuel<120)Command();return;}
  var body=Flight.rb;
  var pos=body.position;
  var delta=pos-Pad;
  var relative=body.linearVelocity-ship.rb.GetPointVelocity(Pad);
  if(state==Mode.Return){
   float range=TernTransit.BrakeRange(relative);
   if(delta.magnitude>range)return;
   motion.Start(body.linearVelocity,body.rotation);
   Debug.Log($"TERN BRAKE {side} range={delta.magnitude:F1} rel={relative.magnitude:F1}");
   Go(Mode.Capture);
  }
  // Arrive in separate holding lanes. Only one aircraft can occupy the deck.
  // Return to the holding point if the deck becomes unsafe during descent.
  if(state==Mode.Final&&!BayClear()){Go(Mode.Capture);}
  bool final=state==Mode.Final;
  if(!BayClear()||delta.magnitude>160)reserved=false;
  else if(!final&&delta.magnitude<105&&Free)reserved=true;
  bool cleared=final||reserved||(delta.magnitude>105&&BayClear()&&Free);
  float flat=Vector3.ProjectOnPlane(delta,Vector3.up).magnitude;
  float extra=Mathf.Clamp((flat-75)*.075f,0,130);
  var aim=Pad;
  if(!final){
   aim+=socket.up*(Gate+(cleared?0:8))+Vector3.up*extra;
   if(!cleared)aim+=socket.right*(side*21)-socket.forward*11;
   else aim+=socket.right*(side*Mathf.Clamp((flat-30)*.19f,0,27));
  }else{
   if(age>.47f)Extend(Height*Mathf.SmoothStep(0,1,(age-.47f)/1.42f));
   if(rail<Height)aim+=socket.up*(Height-rail)*2.1f;
  }
  var deck=ship.rb.GetPointVelocity(aim);
  motion.Velocity=body.linearVelocity;
  motion.Approach(pos,aim,deck,socket.rotation,final,feedForward,dt);
  motion.FlyApproach(body,dt);
  model.Power(Flight.transform.InverseTransformDirection(motion.Jets)*(final?.44f:.72f));
  float error=Vector3.Distance(aim,pos);
  float speed=(body.GetPointVelocity(pos)-deck).magnitude;
  float angle=Quaternion.Angle(socket.rotation,body.rotation);
  bool matched=cleared&&error<(final?.055f:.6f)&&speed<(final?.28f:1.2f)&&angle<(final?3:8);
  stable=matched?stable+dt:0;
  if(!final&&stable>.34f)Go(Mode.Final);
  if(final&&rail==Height&&stable>.12f){
   Debug.Log($"TERN LATCH {side} offset={error:F3} rel={speed:F3} angle={angle:F2} wing={spread:F2}");
   seating=socket.InverseTransformPoint(pos)-home-Vector3.up*rail;
   latchThrust=socket.InverseTransformDirection(motion.Jets)*.44f;
   Release();transform.SetParent(socket,false);transform.localPosition=home+Vector3.up*rail+seating;
   transform.localRotation=Quaternion.identity;
   ship.weaponManager.hardpointSets.Last().hardpoints[0].ModifyMass(22);
   abort=false;Go(Mode.Dock);
  }
 }
}
