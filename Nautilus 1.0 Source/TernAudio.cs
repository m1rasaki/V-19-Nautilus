using HarmonyLib;
using UnityEngine;
using System.Collections.Generic;

// Lives on the visual that leaves the cradle and survives both handoffs.
// Only borrow sound references and mixer routing from the loaded game.
sealed class TernAudio {
 readonly AudioSource spool,wash;
 readonly List<Channel> native=new List<Channel>();
 readonly List<ParticleSystem> exhaust=new List<ParticleSystem>();
 bool braking;
 float blend,run,thrust;
 static readonly string[] air={"turbineAirAudio","intakeAirAudio","intakeAirDistantAudio","exhaustAirMinAudio","exhaustAirMaxAudio","exhaustAirDistantAudio","distantAudio"};
 static readonly string[] fan={"turbineSpoolAudio","turbineIntakeAudio"};
 static T Read<T>(object c,string key) where T:class =>
  c!=null?AccessTools.Field(c.GetType(),key)?.GetValue(c) as T:null;

 public TernAudio(Transform root){
  var donor=Encyclopedia.Lookup["UCAV1"].unitPrefab;
  var a=donor.GetComponent<Aircraft>();
  var motor=donor.GetComponentInChildren<Turbofan>(true);
  var fallback=Encyclopedia.Lookup["VTOLTrainer1"].unitPrefab.GetComponent<Aircraft>();
  AudioSource Loop(string name,AudioSource source,AudioClip exterior,string backup){
   if(!exterior&&(!source||!source.resource))source=Read<AudioSource>(fallback,backup);
   if(!exterior&&(!source||!source.resource))return null;
   var node=new GameObject(name);
   node.transform.SetParent(root,false);
   var s=node.AddComponent<AudioSource>();
   s.playOnAwake=false;s.loop=true;s.volume=0;s.spatialBlend=1;
   if(exterior)s.clip=exterior;else s.resource=source.resource;
   if(source)s.outputAudioMixerGroup=source.outputAudioMixerGroup;
   s.rolloffMode=AudioRolloffMode.Logarithmic;s.minDistance=28;s.maxDistance=2800;
   s.dopplerLevel=.35f;s.priority=100;
   return s;
  }
  var turbine=Read<AudioSource>(motor,"turbineSpoolAudio");
  spool=Loop("Tern turbine",turbine?turbine:Read<AudioSource>(a,"turbineAirAudio"),
   turbine?Read<AudioClip>(motor,"exteriorSpoolSound"):Read<AudioClip>(a,"turbineAirExteriorSound"),"turbineAirAudio");
  wash=Loop("Tern jet wash",Read<AudioSource>(a,"exhaustAirMaxAudio"),null,"exhaustAirMinAudio");
 }

 // Fade only the spawned scout's engine channels. Preserve volume changes
 // made by the native distance, aspect and RPM controller between frames.
 sealed class Channel {
  readonly AudioSource source;
  float baseVolume,last=-1;
  public Channel(AudioSource s){source=s;}
  public void Gain(float gain){
   if(!source)return;
   if(source.volume!=last)baseVolume=source.volume;
   source.volume=baseVolume*gain;last=source.volume;
  }
 }
 public void Handoff(Aircraft aircraft){
  native.Clear();exhaust.Clear();braking=false;
  var seen=new HashSet<AudioSource>();
  void Add(object c,string[] names){
   foreach(var key in names){
    var s=Read<AudioSource>(c,key);
    if(s&&seen.Add(s))native.Add(new Channel(s));
   }
  }
  Add(aircraft,air);
  foreach(var motor in aircraft.GetComponentsInChildren<Turbofan>(true))Add(motor,fan);
  foreach(var nozzle in aircraft.GetComponentsInChildren<JetNozzle>(true)){
   var haze=Read<ParticleSystem>(Read<object>(nozzle,"heatHaze"),"system");
   var glow=Read<ParticleSystem>(nozzle,"glow");
   if(haze)exhaust.Add(haze);
   if(glow)exhaust.Add(glow);
   var burners=Read<System.Array>(nozzle,"afterburners");
   if(burners!=null)foreach(var burner in burners)Add(burner,new[]{"source","distantSource"});
  }
  blend=0;
  foreach(var c in native)c.Gain(0);
 }
 static void Drive(AudioSource s,float level,float pitch){
  if(!s)return;
  s.pitch=pitch;
  s.volume=level;
  if(level>.0001f){if(!s.isPlaying)s.Play();}
  else if(s.isPlaying)s.Stop();
 }
 public void ResumeFlight(){
  braking=false;
  foreach(var fx in exhaust)if(fx){var emission=fx.emission;emission.enabled=true;}
 }
 public void Tick(Tern scout){
  var mode=scout.state;
  float dt=Time.deltaTime;
  bool lift=mode==Tern.Mode.Lift, boost=mode==Tern.Mode.Boost;
  bool final=mode==Tern.Mode.Final,approach=mode==Tern.Mode.Capture;
  bool flying=scout.Flight;
  float load=Mathf.Clamp01(scout.motion.Jets.magnitude/19.6f);
  // Terminal flight uses the scout controller. The donor AI can still ask
  // for full power at low speed. Let existing particles dissipate naturally.
  if((approach||final)&&!braking){
   braking=true;
   foreach(var fx in exhaust)if(fx){
    var emission=fx.emission;emission.enabled=false;
   }
  }
  if(!flying){native.Clear();exhaust.Clear();braking=false;}
  // Spin up while still supported, ease back during the approach, then
  // wind down on the cradle even after the flight object is destroyed.
  float target=lift?Mathf.SmoothStep(0,1,(scout.Age-.52f)/2.12f):
    final?.56f+.21f*load:approach?.65f+.25f*load:boost||flying?1:0;
  float slew=mode==Tern.Mode.Lost?12:mode==Tern.Mode.Dock?.42f:.86f;
  run=Mathf.MoveTowards(run,target,dt*slew);
  thrust=Mathf.MoveTowards(thrust,lift?.55f*target:boost||approach||final?load:0,dt*2.4f);
  float before=blend;
  blend=Mathf.MoveTowards(blend,flying&&!braking?1:0,dt/1.05f);
  if(flying&&(before!=blend||blend<1)){
   foreach(var c in native)c.Gain(Mathf.Sqrt(blend));
  }
  float bridge=Mathf.Sqrt(1-blend);
  float engine=run*bridge;
  Drive(spool,engine*.57f,.49f+.85f*run+.07f*thrust);
  Drive(wash,engine*run*(.24f+.5f*thrust),.65f+.38f*run+.18f*thrust);
 }
}
