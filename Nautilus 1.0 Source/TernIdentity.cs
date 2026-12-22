using System;
using HarmonyLib;
using UnityEngine;
using Object=UnityEngine.Object;

// Unit.Awake runs synchronously inside Spawner.SpawnAircraft, before either
// HUDUnitMarker or UnitMapIcon can cache the unit. Never edit the shared prefab.
static class TernIdentity {
 [ThreadStatic] static AircraftDefinition pending;
 static Sprite mark;
 public static void Register(){
  if(!Encyclopedia.Lookup.TryGetValue("UCAV1",out var src))return;
  foreach(string n in new[]{"01","02"}){
   string key="v19_tern_"+n;
   if(Encyclopedia.Lookup.ContainsKey(key))continue;
   if(!mark)mark=MakeMark();
   var d=Object.Instantiate((AircraftDefinition)src);
   d.hideFlags=HideFlags.HideAndDontSave;
   d.name=d.jsonKey=key;
   d.unitName="Tern "+n;d.code="TERN "+n;d.bogeyName="Tern";
   // Unit.OnEnable derives the AeroPart force radius from these bounds.
   // Retain the native aerodynamic stations even with a smaller visible mesh.
   d.mapOrient=true;d.mapIcon=d.friendlyIcon=d.hostileIcon=mark;
   d.ShowInEncyclopedia=false;d.dontAutomaticallyAddToEncyclopedia=true;
   var index=Encyclopedia.i.IndexLookup;
   ((INetworkDefinition)d).LookupIndex=index.Count;index.Add(d);
   Encyclopedia.Lookup.Add(key,d);
  }
 }
 public static Aircraft Spawn(int side,Func<AircraftDefinition,Aircraft> spawn){
  Register();
  var saved=pending;
  try{
   pending=(AircraftDefinition)Encyclopedia.Lookup[side<0?"v19_tern_01":"v19_tern_02"];
   return spawn(pending);
  }finally{pending=saved;}
 }
 [HarmonyPatch(typeof(Unit),"Awake")]
 static class Identify {
  static void Prefix(Unit __instance){
   if(pending!=null&&__instance is Aircraft&&__instance.definition==Encyclopedia.Lookup["UCAV1"]){
    __instance.definition=pending;pending=null;
   }
  }
 }
 // Simplified planform of the deployed scout. White coverage for the game's
 // own faction tint. Preserve wing breaks and the gap between the twin fins.
 static Sprite MakeMark(){
  const int size=96;
  var tx=new Texture2D(size,size,TextureFormat.RGBA32,true,true){
   name="Tern plan",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Trilinear,hideFlags=HideFlags.HideAndDontSave};
  Vector2[] profile={
   new Vector2(0,32),new Vector2(5,31),new Vector2(8,27),new Vector2(10,13),
   new Vector2(23,16),new Vector2(40,10),new Vector2(45,6),new Vector2(46,0),
   new Vector2(44,-2),new Vector2(23,3),new Vector2(10,-4),new Vector2(7,-15),
   new Vector2(13,-29),new Vector2(9,-29),new Vector2(4,-23),new Vector2(4,-27),new Vector2(0,-27)};
  var pixels=new Color32[size*size];
  for(int y=0;y<size;y++)for(int x=0;x<size;x++){
   int count=0;
   for(int i=0;i<4;i++)for(int j=0;j<4;j++){
    float u=Mathf.Abs(x+(i+.5f)*.25f-48),v=y+(j+.5f)*.25f-48;
    bool inside=false;
    for(int k=1;k<profile.Length;k++){
     var a=profile[k-1];var b=profile[k];
     if((a.y>v)!=(b.y>v)&&u<a.x+(b.x-a.x)*(v-a.y)/(b.y-a.y))inside=!inside;
    }
    if(inside)count++;
   }
   pixels[x+y*size]=new Color32(255,255,255,(byte)((count*255+8)/16));
  }
  tx.SetPixels32(pixels);tx.Apply(true,true);
  var s=Sprite.Create(tx,new Rect(0,0,size,size),new Vector2(.5f,.5f),100,0,SpriteMeshType.FullRect);
  s.name="Tern plan";s.hideFlags=HideFlags.HideAndDontSave;return s;
 }
}

