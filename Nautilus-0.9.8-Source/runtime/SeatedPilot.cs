using UnityEngine;

// The stock pilot uses a generic armature, so Animator.SetIKPosition is unavailable.
// Solve in the seated pilot's frame after animation. Leave the spine, head and
// all native death and ejection poses under the game's control.
sealed class SeatedPilot {
 sealed class Limb {
  readonly Transform root,mid,end;
  readonly Vector3 guide;
  readonly Quaternion orientation,rootBase,midBase;
  readonly float upper,lower;
  public Limb(Transform tip,Vector3 pole,Quaternion rotation){
   end=tip;mid=end.parent;root=mid.parent;guide=pole;orientation=rotation;
   rootBase=root.localRotation;midBase=mid.localRotation;
   upper=Vector3.Distance(root.position,mid.position);
   lower=Vector3.Distance(mid.position,end.position);
  }
  public void Aim(Vector3 target,Quaternion frame){
   root.localRotation=rootBase;mid.localRotation=midBase;
   var start=root.position;
   var axis=(target-start).normalized;
   float reach=Mathf.Clamp(Vector3.Distance(start,target),Mathf.Abs(upper-lower)+.001f,upper+lower-.001f);
   float along=(upper*upper-lower*lower+reach*reach)/(2*reach);
   float height=Mathf.Sqrt(Mathf.Max(0,upper*upper-along*along));
   var bend=Vector3.ProjectOnPlane(frame*guide,axis).normalized;
   var joint=axis*along+bend*height;
   root.rotation=Quaternion.FromToRotation(mid.position-start,joint)*root.rotation;
   mid.rotation=Quaternion.FromToRotation(end.position-mid.position,axis*reach-joint)*mid.rotation;
   end.rotation=frame*orientation;
  }
 }
 // Keep the Animator's own chains intact. Evaluating a culled generic rig
 // during camera culling can rewrite those bones after LateUpdate.
 readonly Pilot pilot;
 readonly SkinnedMeshRenderer skin;
 readonly Transform[] stock;
 readonly System.Collections.Generic.Dictionary<Transform,Transform> links=new System.Collections.Generic.Dictionary<Transform,Transform>();
 bool bound;
 Transform Link(Transform old,Transform parent){
  var node=new GameObject("V19_"+old.name).transform;
  node.SetParent(parent,false);node.localPosition=old.localPosition;node.localScale=old.localScale;node.localRotation=old.localRotation;
  links.Add(old,node);return node;
 }
 Transform Chain(Transform end){
  var root=end.parent.parent;
  var first=Link(root,root.parent);
  return Link(end,Link(end.parent,first));
 }
 readonly Limb stickArm,powerArm,leftLeg,rightLeg;
 public SeatedPilot(Pilot seat){
  pilot=seat;
  skin=seat.GetComponentInChildren<SkinnedMeshRenderer>(true);
  if(!skin)return;
  stock=skin.bones;
  Transform Find(string name,string middle,string parent){
   foreach(var t in stock)
    if(t&&t.name==name&&t.parent&&t.parent.name==middle&&t.parent.parent&&t.parent.parent.name==parent)return Chain(t);
   return null;
  }
  Limb Arm(string side,Vector3 pole,Vector3 fingers,float twist){
   var hand=Find("hand_"+side,"forearm_"+side,"upperarm_"+side);
   if(!hand)return null;
   var q=Quaternion.LookRotation(Vector3.Cross(Vector3.left,fingers),fingers);
   return new Limb(hand,pole,q*Quaternion.AngleAxis(twist,Vector3.up));
  }
  Limb Leg(string side,float sign){
   var foot=Find("foot_"+side,"shin_"+side,"thigh_"+side);
   if(!foot)return null;
   var toes=new Vector3(.17f*sign,.27f,1);
   return new Limb(foot,new Vector3(sign*.32f,1,1),Quaternion.LookRotation(Vector3.Cross(Vector3.left,toes),toes));
  }
  powerArm=Arm("L",new Vector3(-.44f,-1,-.85f),new Vector3(-.12f,-.35f,1),-84);
  stickArm=Arm("R",new Vector3(.95f,-1,-.7f),new Vector3(-.58f,-.18f,1),0);
  leftLeg=Leg("L",-1);rightLeg=Leg("R",1);
  if(links.Count!=12)return;
  var driven=(Transform[])stock.Clone();
  for(int i=0;i<stock.Length;i++)if(stock[i]&&links.TryGetValue(stock[i],out var joint))driven[i]=joint;
  skin.bones=driven;bound=true;pilot.onEject+=Release;
 }
 public void Release(){
  if(!bound)return;
  bound=false;
  if(skin)skin.bones=stock;
  if(pilot)pilot.onEject-=Release;
 }
 public void Pose(Transform stick,Transform throttle,Transform left,Transform right){
  if(!bound)return;
  if(!pilot||pilot.dead||pilot.ejected){Release();return;}
  if(!pilot.gameObject.activeInHierarchy)return;
  var frame=throttle.rotation;
  stickArm?.Aim(stick.TransformPoint(.061f,.554f,-.398f),frame);
  powerArm?.Aim(throttle.TransformPoint(-.423f,.993f,2.493f),frame);
  leftLeg?.Aim(left.TransformPoint(-.17f,.324f,2.963f),frame);
  rightLeg?.Aim(right.TransformPoint(.17f,.324f,2.963f),frame);
 }
}
