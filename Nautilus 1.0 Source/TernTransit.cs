
using UnityEngine;

// Short-range flight control. All speeds are inertial m/s, forces are per kg.
// Never steer a position directly toward a waypoint or prescribe a spawn speed.
public sealed class TernTransit {
 public Vector3 Velocity,Acceleration,Jets;
 public float WingLift,AirSpeed;
 public Quaternion Attitude;
 Vector3 demand,heading;
 float targetSpeed;
 static Vector3 Flat(Vector3 v)=>new Vector3(v.x,0,v.z);
 public void Start(Vector3 v,Quaternion q){
  Velocity=v; Attitude=q;
  heading=Flat(q*Vector3.forward).normalized;
  targetSpeed=Mathf.Clamp(Flat(v).magnitude+10,145,218);
  demand=Acceleration=Vector3.zero;
 }
 // Braking starts before the closest approach. Account for crossing tracks
 // and opposite headings as well as a head-on closing rate.
 public static float BrakeRange(Vector3 relative){
  float speed=Flat(relative).magnitude;
  return Mathf.Clamp(190+speed*.65f+speed*speed/19,340,5800);
 }
 public void Depart(Vector3 pos,int side,float t,float dt){
  var dir=Quaternion.AngleAxis(side*11*Mathf.SmoothStep(0,1,(t-.5f)/3),Vector3.up)*heading;
  float falloff=Mathf.SmoothStep(0,1,(t-.25f)/1.75f);
  var push=Vector3.ClampMagnitude((dir*targetSpeed-Flat(Velocity))*.95f,13.5f)*falloff;
  push.y=Mathf.Clamp((18-Velocity.y)*1.3f,-6,7.4f);
  Step(pos,push,Quaternion.LookRotation(dir),0,dt);
  Velocity+=Acceleration*dt;
 }
 // Stopping envelope v² <= 2 a s, with a proportional terminal region.
 static float Close(float distance,float braking,float response,float cap){
  return Mathf.Min(cap,Mathf.Min(Mathf.Sqrt(2*braking*distance),response*distance));
 }
 public void Approach(Vector3 pos,Vector3 goal,Vector3 deckSpeed,Quaternion deck,bool final,Vector3 feedForward,float dt){
  Vector3 delta=goal-pos;
  float range=Flat(delta).magnitude;
  float along=Close(range,7.3f,final?1.65f:1.12f,124);
  float sink=Close(Mathf.Abs(delta.y),4.4f,final?1.55f:1.3f,final?1.45f:24);
  var relative=Flat(delta).normalized*along+Vector3.up*(Mathf.Sign(delta.y)*sink);
  var wanted=deckSpeed+relative;
  // Do not run out of energy in pursuit of a fast-moving aircraft.
  wanted=Vector3.ClampMagnitude(Flat(wanted),235)+Vector3.up*wanted.y;
  var e=wanted-Velocity;
  var push=Vector3.ClampMagnitude(Flat(e)*(range<24?3.9f:1.18f),14.2f);
  push.y=Mathf.Clamp(e.y*(Mathf.Abs(delta.y)<10?4.2f:1.6f),-6,8);
  var relativeSpeed=(Velocity-deckSpeed).magnitude;
  var align=final?1:1-Mathf.SmoothStep(0,1,Mathf.Max(range/60,relativeSpeed/28));
  Step(pos,push+feedForward*(1-Mathf.Clamp01(range/48)),deck,align,dt);
 }
 void Step(Vector3 pos,Vector3 request,Quaternion destination,float align,float dt){
  demand=Vector3.MoveTowards(demand,request,dt*21);
  var air=Velocity-LevelInfo.i.GetWind(pos.ToGlobalPosition());
  AirSpeed=air.magnitude;
  var forward=Attitude*Vector3.forward;
  var up=Attitude*Vector3.up;
  float axial=Mathf.Max(0,Vector3.Dot(air,forward));
  float angle=Mathf.Abs(Mathf.Atan2(Vector3.Dot(up,air),Mathf.Max(.01f,axial))*Mathf.Rad2Deg);
  float rho=LevelInfo.GetAirDensity(pos.GlobalY())/LevelInfo.GetAirDensity(0);
  // Wing loading, angle-of-attack falloff and a lift ceiling. The flight
  // controller unloads the wing as needed. Cold jets support the deficit.
  float effective=rho*axial*axial*(1-Mathf.SmoothStep(0,1,(angle-12)/14));
  Vector3 required=demand-Physics.gravity;
  var liftDir=Vector3.ProjectOnPlane(up,air).normalized;
  var drag=-air*(.00012f*rho*AirSpeed);
  var brake=Vector3.ClampMagnitude(Vector3.Project(demand,air),.00048f*rho*AirSpeed*AirSpeed);
  if(Vector3.Dot(brake,air)<0)drag+=brake;
  WingLift=Mathf.Clamp(Vector3.Dot(required-drag,liftDir),0,Mathf.Min(25,effective*.0022f));
  Vector3 remaining=required-drag-liftDir*WingLift;
  var prop=forward*Mathf.Clamp(Vector3.Dot(remaining,forward),0,18);
  Jets=Vector3.ClampMagnitude(remaining-prop,19.6f);
  Acceleration=Physics.gravity+liftDir*WingLift+drag+prop+Jets;
  // Bank into turns and flare under braking. At low airspeed yaw comes from
  // differential jets, so the nose can align before the last descent.
  float wing=Mathf.SmoothStep(0,1,(Flat(air).magnitude-12)/44);
  var nose=Vector3.Slerp(Flat(destination*Vector3.forward).normalized,Flat(air).normalized,wing);
  if(nose.sqrMagnitude<.01f)nose=heading;
  var right=Vector3.Cross(Vector3.up,nose).normalized;
  float bank=-Mathf.Atan2(Vector3.Dot(demand,right),9.81f)*Mathf.Rad2Deg;
  float path=Mathf.Atan2(air.y,Mathf.Max(10,Flat(air).magnitude))*Mathf.Rad2Deg;
  float pitch=Mathf.Clamp(path,-18,18)*wing+Mathf.Clamp(-Vector3.Dot(nose,demand)*.65f,-4,8)*(1-wing);
  var aim=Quaternion.LookRotation(nose)*Quaternion.Euler(-pitch,0,bank*Mathf.Lerp(.4f,1,wing));
  Attitude=Quaternion.RotateTowards(Attitude,Quaternion.Slerp(aim,destination,align),dt*Mathf.Lerp(78,55,wing));
 }
 // Keep the network unit, AI, hitboxes and HUD marker alive during braking.
 // Replace the donor's accumulated aerodynamic forces during powered approach
 // only. Physics still integrates gravity, thrust, impulses and collisions.
 public void FlyApproach(Rigidbody body,float dt){
  var g=body.useGravity?Physics.gravity:Vector3.zero;
  body.AddForce(body.mass*(Acceleration-g)-body.GetAccumulatedForce(dt));
  body.AddTorque(-body.GetAccumulatedTorque(dt));
  (Attitude*Quaternion.Inverse(body.rotation)).ToAngleAxis(out float angle,out var axis);
  if(angle>180)angle-=360;
  body.angularVelocity=Mathf.Abs(angle)<.001f?Vector3.zero:axis*(angle*Mathf.Deg2Rad/dt);
 }
}




