using System.Linq;
using UnityEngine;
using HarmonyLib;
using System.Collections.Generic;
[DefaultExecutionOrder(550)]
public sealed class Airframe:MonoBehaviour {
 sealed class Panel {
  public Transform node,driver,anchor;
  public Quaternion basis;
  public Mesh mesh;
  public Vector3[] skin,norm,work,light,axis,pin;
  public float[] weight; public int[] moving;
  public bool vertical;
  public float last=-999;
  public UnitPart part;
 }
 readonly List<Panel> surfaces=new List<Panel>();
 void Awake(){
  var craft=GetComponent<Aircraft>();
  var drives=V19Gear.Panels(craft).Where(r=>r&&r.name=="V19_Skin"&&r.transform.parent.name.EndsWith("_visible")).Select(r=>r.transform.parent).Distinct().ToDictionary(t=>t.name);
  foreach(var r in V19Gear.Panels(craft)){
   if(!r)continue;
   var partName=r.transform.parent.name;
   bool rib=r.name=="V19_Frame"&&(partName.StartsWith("vstab")||partName.StartsWith("wing2_")||partName.StartsWith("wingtip_")||partName.StartsWith("wing1_"));
   if(!rib&&!(r.name=="V19_Skin"||r.name=="V19_Return"))continue;
   var node=r.transform;var driver=node.parent;
   if(rib){
    var tag=partName.StartsWith("vstab")?"rudder_visible":(partName.StartsWith("wing1_")?"flap_":"aileron_")+partName.Last()+"_visible";
    if(!drives.TryGetValue(tag,out driver)||node.GetComponent<MeshFilter>().sharedMesh.bounds.min.z>(tag.StartsWith("rudder")?-5.99f:-1.97f))continue;
   }
   if(!driver.name.EndsWith("_visible"))continue;
   var m=node.GetComponent<MeshFilter>().mesh;m.MarkDynamic();int n=m.vertexCount;
   var j=new Panel{node=node,driver=driver,basis=Quaternion.Inverse(transform.rotation)*driver.rotation,mesh=m,
    skin=m.vertices,norm=m.normals,work=new Vector3[n],light=new Vector3[n],weight=new float[n],axis=new Vector3[n],pin=new Vector3[n],
    vertical=driver.name.StartsWith("rudder"),part=node.GetComponentInParent<UnitPart>(true)};
   bool elev=driver.name.StartsWith("elevator");
   for(int i=0;i<n;i++){
    var p=j.skin[i];float x=2.95f+(Mathf.Abs(p.x)-2.95f)/1.53f;
    float hinge=elev?-5.98f:j.vertical?-5.94f:-1.916f;
    float y=elev?Mathf.Lerp(1.17f,1.394f,Mathf.InverseLerp(1.89f,3.26f,Mathf.Abs(p.x))):
     x<4.23f?Mathf.Lerp(.448f,.466f,(x-3)/1.23f):x<5.42f?Mathf.Lerp(.466f,.59f,(x-4.23f)/1.19f):Mathf.Lerp(.59f,.75f,(x-5.42f)/.65f);
    float f=Mathf.Clamp01((p.y-.41f)/2.38f);
    j.pin[i]=j.vertical?new Vector3(Mathf.Sign(p.x)*(1.236f+.978f*f+.079f*Mathf.Sin(f*Mathf.PI)),p.y,hinge):new Vector3(p.x,y,hinge);
    j.axis[i]=j.vertical?new Vector3(Mathf.Sign(p.x)*.38f,1,0).normalized:new Vector3(1,Mathf.Sign(p.x)*(elev?.16f:x<4.23f?.01f:.1f),0).normalized;
    j.weight[i]=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.055f,.18f,hinge-p.z));
    if(elev)j.weight[i]*=Mathf.SmoothStep(0,1,Mathf.InverseLerp(2.14f,2.28f,Mathf.Abs(p.x)));
    if(j.vertical)j.weight[i]*=Mathf.SmoothStep(0,1,Mathf.InverseLerp(1.58f,1.76f,p.y));
   }
   j.moving=Enumerable.Range(0,n).Where(i=>j.weight[i]>.0001f).ToArray();
   System.Array.Copy(j.skin,j.work,n);System.Array.Copy(j.norm,j.light,n);
   j.anchor=transform;
   if(rib)j.anchor=node.parent;
   else if(j.vertical)j.anchor=V19Gear.Panels(craft).First(t=>t&&t.name=="V19_Skin"&&t.transform.parent.name==(m.bounds.center.x<0?"vstab1":"vstab2")).transform;
   else if(driver.name.StartsWith("flap")||driver.name.StartsWith("aileron")){
    string fixedName=(driver.name.StartsWith("flap")?"wing1_":"wing2_")+driver.name.Split('_')[1];
    j.anchor=V19Gear.Panels(craft).First(t=>t&&t.name=="V19_Skin"&&t.transform.parent.name==fixedName).transform;
   }
   if(!rib){node.SetParent(j.anchor,false);node.localPosition=Vector3.zero;node.localRotation=Quaternion.identity;node.localScale=Vector3.one;}
   surfaces.Add(j);
  }
  Debug.Log("Nautilus hinge meshes="+surfaces.Count);
 }
 void LateUpdate(){
  foreach(var j in surfaces){
   if(!j.node||!j.driver)continue;
   if(j.vertical&&!j.node.name.Equals("V19_Frame")&&j.anchor&&j.anchor.GetComponentInParent<UnitPart>() is UnitPart fin&&fin.IsDetached())continue;
   if(j.part&&j.part.IsDetached()){if(j.node.parent!=j.part.transform)j.node.SetParent(j.part.transform,true);continue;}
   Quaternion d=Quaternion.Inverse(transform.rotation)*j.driver.rotation*Quaternion.Inverse(j.basis);
   float degrees=2*Mathf.Atan2(j.vertical?d.y:d.x,d.w)*Mathf.Rad2Deg;
   degrees=Mathf.Clamp(Mathf.DeltaAngle(0,degrees),-50,50);
   if(j.anchor&&j.node.parent!=j.anchor){j.node.SetParent(j.anchor,false);j.node.localPosition=Vector3.zero;j.node.localRotation=Quaternion.identity;j.node.localScale=Vector3.one;}
   if(Mathf.Abs(j.last-degrees)<.055f)continue;
   j.last=degrees;
   foreach(int i in j.moving){
    var q=Quaternion.AngleAxis(degrees*j.weight[i],j.axis[i]);
    j.work[i]=j.pin[i]+q*(j.skin[i]-j.pin[i]);j.light[i]=q*j.norm[i];
   }
   j.mesh.vertices=j.work;j.mesh.normals=j.light;j.mesh.RecalculateBounds();
  }
 }
 void OnDestroy(){foreach(var j in surfaces)if(j.mesh)Destroy(j.mesh);}
}
[HarmonyPatch(typeof(Aircraft),"SetCockpitRenderers")]
static class PilotDeck {
 static void Postfix(Aircraft __instance,bool enabled,Renderer[] ___cockpitRenderers,Renderer[] ___exteriorRenderers){
  var a=__instance;if(!a.definition||a.definition.jsonKey!="v19_nautilus")return;
  if(enabled)foreach(var r in ___cockpitRenderers)if(r)r.enabled=false;
  foreach(var r in ___exteriorRenderers){
   if(!r||r.name!="V19_Deck"||!r.sharedMaterial)continue;
   if(!r.transform.IsChildOf(a.transform)&&!r.GetComponentInParent<UnitPart>())continue;
   r.gameObject.layer=enabled?3:0;r.enabled=true;
  }
  a.GetComponent<NautilusCabin>()?.Inside(enabled);
 }
}
