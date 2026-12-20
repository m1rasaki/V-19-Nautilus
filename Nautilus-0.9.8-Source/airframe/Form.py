"""V-19 • fair body R7. Y up, Z forward, metres.
A single signed field carries the marine hull, shoulders, twin nacelles, high wing,
afterbody and tail surfaces. A shared quad shell is recovered on zero crossings.
"""
import numpy as np, math,sys,time
from pathlib import Path
R=Path(__file__).parent
F=np.float32
def curve(x,stations):
 a=np.array(stations,dtype=float);u=a[:,0];y=a[:,1:];d=np.diff(y,axis=0)/np.diff(u)[:,None]
 m=np.vstack((d[0],(d[1:]+d[:-1])*.5,d[-1]))
 m[1:-1][d[:-1]*d[1:]<=0]=0
 x=np.clip(x,u[0],u[-1]);i=np.clip(np.searchsorted(u,x,side='right')-1,0,len(u)-2)
 h=u[i+1]-u[i];t=(x-u[i])/h
 def row(k):
  return ((1-t)**2*((1+2*t)*y[i,k]+h*t*m[i,k])+t**2*((3-2*t)*y[i+1,k]+h*(t-1)*m[i+1,k])).astype(F)
 return [row(k) for k in range(y.shape[1])]
def blend(a,b,r):return np.minimum(a,b)-np.maximum(r-np.abs(a-b),0)**2*(.25/r)
def cut(a,b,r):return -blend(-a,b,r)
def clip(a,b,r):return -blend(-a,-b,r)
def softabs(v):return np.sqrt(v*v+.001)
def profile(x,y,cx,cy,w,h,p=2.25):
 return ((np.abs((x-cx)/w)**p+np.abs((y-cy)/h)**p)**(1/p)-1)*min(w,h)
# Z / waterline beam / sheer / upper rise / draft
body=[(-6.35,.27,.37,.27,.24),(-5.58,.595,.36,.528,.54),(-4.8,.865,.27,.661,.64),(-3.1,1.146,.079,.917,.908),(-1.35,1.307,-.055,1.116,1.19),(.1,1.34,-.127,1.218,1.272),(1.55,1.279,-.147,1.16,1.16),(2.78,1.155,-.094,1.024,1.004),(4.06,.971,.012,.857,.802),(5.06,.795,.077,.7,.617),(5.89,.59,.162,.473,.426),(6.48,.354,.213,.25,.268),(6.79,.16,.238,.113,.161),(6.9,.018,.21,.026,.034)]
def dimensions(z):return curve(z,body)
def top(x,z):
 w,c,h,b=dimensions(z)
 return c+h*np.maximum(.00001,1-(np.abs(x)/w)**2.32)**(1/2.32)
def edge_radius(v,r,distance,active=1):
 # Taper to a narrow machined land over the last part of the chord.
 full=.043+r*np.sqrt(1-v)*np.polyval([-1.1,.75,1.64,.21],v)
 fade=np.clip(distance/.43,0,1)
 return full-(.043+.21*r-.014)*(1-fade)**2*active
def airfoil(span,ht,z,start,end,thickness,active):
 t=(z-start)/(end-start)
 v=np.clip(t,0,1)
 radius=edge_radius(v,thickness,z-start,active)
 # Reserve the aft 96 mm for a ruled closeout with true split normals.
 return np.maximum(abs(ht-thickness*.18*np.sin(v*np.pi))-radius,np.maximum(start+.096*active-z,z-end))
def wing_section(x):return curve(x,[(0,-3.64,3.26,.43,.453),(1.24,-3.32,2.66,.416,.368),(2.13,-2.62,1.61,.431,.275),(3.04,-2.44,.864,.428,.189),(4.23,-2.44,.067,.447,.13),(5.42,-2.33,-.762,.572,.086),(6.07,-2.3,-1.327,.735,.065),(6.26,-2.24,-1.59,.782,.05)])

def tail_section(x):return curve(x,[(0,-5.16,-2.92,.328,.21),(.84,-5.55,-3.55,.411,.16),(1.315,-6.02,-4.02,.675,.151),(1.89,-6.21,-4.61,1.169,.111),(2.86,-6.37,-5.32,1.351,.079),(3.26,-6.29,-5.58,1.391,.049)])

def generate(step):
 # Odd number of sampling sites centered along X.
 X=np.arange(-math.ceil(6.54/step),math.ceil(6.54/step)+1,dtype=F)*step
 Y=np.arange(-1.76,3.39,step,dtype=F)
 Z=np.arange(-7.02,7.21,step,dtype=F)
 y=Y[None,:];x=np.abs(X[:,None])
 vol=np.empty((len(Z),len(Y),len(X)),F)
 wa,wb,wy,wh=wing_section(x)
 ta,tb,ty,th=tail_section(x)
 fy=np.clip((y-.41)/2.38,0,1)
 fin_x=1.236+fy*.978+.079*np.sin(fy*np.pi)
 fa=-5.93-.528*fy;fb=-2.81-2.655*fy-.22*np.sin(fy*np.pi)
 fw=.051+.195*(1-fy)**2.4
 for i,z in enumerate(Z):
  w,c,h,b=dimensions(z)
  deck=profile(x,y,0,c,w,h,2.32)
  # Waterplane V with a continuous keel radius and a more pronounced chine amidships
  xx=x/w
  lower=c-b+b*(.322*(softabs(xx)-.031)+.29*xx**3+.38*xx**12)
  belly=np.maximum((lower-y)*.76,x-w)
  main=np.where(y>=c,deck,belly)
  main=clip(main,np.maximum(z-6.9,-5.46-z),.042)
  # Rolled chine / lower rubbing ridge, taper before the rounded stem.
  zh=np.clip((z+4.2)/1.71,0,1)*np.clip((6.66-z)/1.57,0,1)
  def lip(beam,level,a,b):
   return np.maximum(np.sqrt(((x-beam)/a)**2+((y-level)/b)**2)-1,-1)*b
  if zh>.061:
   main=blend(main,lip(w-.047*zh,c-.018,.123*zh,.055*zh),.058*zh)
   keelx=w*.48
   keely=c-b*.779
   main=blend(main,lip(keelx,keely,.091*zh,.051*zh),.047*zh)
  # uninterrupted fuselage shoulders
  wing=airfoil(x,y-wy,z,wa,wb,wh,np.clip((x-2.82)/.16,0,1))
  wing=clip(wing,x-6.155,.015)
  main=blend(main,wing,.135)
  # one flowing fairing on each side of the boat, with a tapered run-out
  sx,sy,sw,sh=curve(z,[(-4.82,.81,.131,.08,.126),(-3.85,1.021,-.038,.229,.279),(-2.66,1.215,-.245,.408,.524),(-2.04,1.485,-.352,.531,.757),(-1.29,1.53,-.419,.541,.838),(.16,1.558,-.46,.566,.856),(1.48,1.518,-.382,.509,.789),(2.73,1.361,-.191,.426,.547),(3.49,1.104,-.006,.295,.327),(4.16,.781,.144,.11,.083)])
  shoe=profile(x,y,sx,sy,sw,sh,2.58)
  shoe=clip(shoe,max(-4.76-z,z-4.13),.074)
  main=blend(main,shoe,.125)
  t=np.clip((z+2.62)/1.5,0,1)*np.clip((3.35-z)/1.37,0,1)
  if t>.04:
   main=blend(main,lip(sx+sw*.965,sy-.101,.079*t,.047*t),.044*t)
  # Intake shoulder, blade tunnel, socket. The x and y sections vary together.
  ex,ey,ew,eh=curve(z,[(-3.29,2.36,.439,.655,.626),(-2.84,2.307,.462,.682,.656),(-1.38,2.13,.51,.733,.697),(-.33,1.949,.552,.829,.754),(1.03,1.916,.586,.802,.719),(1.95,1.909,.584,.745,.677),(2.53,1.908,.566,.682,.63)])
  pod=profile(x,y,ex,ey,ew,eh,2.78)
  mouth=2.276-.188*(x-1.91)+.158*(y-.574)
  pod=clip(pod,np.maximum(z-mouth,-2.904-z),.052)
  main=blend(main,pod,.101)
  if z>1.405:
   taper=np.clip((z-1.42)/.9,0,1)
   hole=profile(x,y,1.91,.573,.45+.071*taper,.4+.074*taper,2.32)
   hole=np.maximum(hole,1.49-z)
   main=cut(main,hole,.042)
  # Tapered tailplane. Twin fin root blends grow out of the structural booms.
  plane=clip(airfoil(x,y-ty,z,ta,tb,th,np.clip((x-1.35)/.15,0,1)),x-3.194,.014)
  main=blend(main,plane,.028)
  beamx,beamy,beamw,beamh=curve(z,[(-6.29,1.39,.54,.068,.083),(-5.91,1.4,.56,.213,.222),(-4.76,1.383,.368,.328,.367),(-3.85,1.338,.26,.416,.418),(-2.62,1.15,.315,.423,.46),(-1.66,1.08,.441,.215,.235)])
  # Set the underlying boom inside the eight-sided removable fairing.
  seat=np.clip((-z-4.05)/.7,0,1)
  beamw*=1-.19*seat
  beamh*=1-.21*seat
  beam=clip(profile(x,y,beamx,beamy,beamw,beamh,4.45),max(-6.035-z,z+1.7),.022)
  main=blend(main,beam,.035+.115*np.clip((z+3.9)/1.3,0,1))
  fin=airfoil(fy,x-fin_x,z,fa,fb,fw,np.clip((y-.65)/.18,0,1))
  fin=clip(fin,np.maximum(.305-y,y-2.79),.016)
  main=blend(main,fin,.037)
  if z < -4.35:
   # Narrow the fairing where it sits inside the boom, retaining the
   # top of the fin and both exposed faces of the horizontal stabilizer.
   trim=np.clip((-z-4.35)/.45,0,1)*np.clip((x-1.066)/.136,0,1)*np.clip((1.485-x)/.16,0,1)
   main=main+.085*trim*np.clip((y-.55)/.16,0,1)*np.clip((1.04-y)/.19,0,1)
  # low, filleted dorsal spine. It meets the canopy rail as a single continuous crest.
  sz,sr=curve(z,[(-5.2,.8,.06),(-3.3,.97,.168),(-1.56,1.08,.287),(-.18,1.113,.36),(.82,1.071,.42),(1.37,.931,.39),(1.86,.716,.17)])
  spine=clip(profile(x,y,0,sz,.47+sr*.41,sr,2.4),max(-5.16-z,z-1.78),.065)
  main=blend(main,spine,.189)
  # One molded dorsal fairing running into the tail structure.
  if -4.91<z<.81:
   deckW,deckH=curve(z,[(-4.91,.231,.759),(-4.39,.538,1.061),(-3.966,.731,1.331),(-3.716,.754,1.418),(-3.18,.789,1.427),(-2.18,.827,1.427),(-1.891,.858,1.477),(-1.521,.881,1.619),(-.963,.822,1.733),(-.543,.694,1.715),(-.042,.476,1.532),(.81,.248,1.258)])
   section=profile(x,y,0,.885,deckW,max(.093,deckH-.885),3.34)
   section=clip(section,max(-4.81-z,z-.69),.123)
   main=blend(main,section,.164)
   # Recessed service bed, with a continuous bottom and round internal corners
   rim=clip(x-.725,abs(z+2.895)-1.024,.128)
   main=blend(main,clip(rim,abs(y-1.237)-.191,.069),.102)
   slot=clip(x-.578,abs(z+2.895)-.857,.081)
   main=cut(main,clip(slot,1.293-y,.039),.034)
   # Dorsal array-to-skin scarf
   if -1.89<z<.25:
    seam=np.sqrt((x/.705)**2+((z+.839)/.945)**2)
    groove=np.maximum(abs(seam-1)*.59-.017,1.449-y)
    main=main+.012*np.exp(-((seam-1)/.041)**2)*np.clip((y-1.41)/.094,0,1)
  # Keep the bridge below the separately lofted dorsal panels.
  if -5.55<z<-3.69:
   roof=np.interp(z,[-5.55,-5.33,-4.84,-4.03,-3.76,-3.69],[.96,.941,.983,1.228,1.415,1.47])
   cap=clip(roof-y-.29*np.maximum(0,x-.54),x-.901,.047)
   main=cut(main,cap,.034)
  # Exhaust clearances. Keep the entire swept quadrant open, including 20 deg of braking.
  for xx0,yy0,zz0,rr in [(0,.36,-5.398,.518),(2.32,.46,-2.86,.541)]:
   if z>zz0+1.22:continue
   dx=x-xx0;dy=y-yy0;dz=z-zz0
   # distance from bearing to quadrant between cruise and 110 degrees
   away=np.where(dy*.342+dz*.94>0,np.where(.342*dz-.94*dy>0,.342*dy+.94*dz,np.hypot(dy,dz)),np.maximum(0,dy))
   sweep=np.sqrt(dx*dx+away*away)-rr-.031
   sweep=clip(sweep,np.hypot(dy,dz)-1.09,.085)
   main=cut(main,sweep,.021 if z < -3.7 else .041)
  if .75<z<5.37:
   well=(((x/.56)**4+abs((z-2.95)/1.98)**4)**.25-1)*.56
   main=cut(main,clip(well,.205-y,.097),.034)
  # Flanged wheel wells. Retain an unbroken roof between nose bay and crew tub.
  for cx,cz,hw,hl,y0,slope,roof in [(0,3.12,.247,.935,-1.045,.189,-.096),(1.59,-1.082,.259,.927,-1.253,0,-.087)]:
   if abs(z-cz)>hl+.42:continue
   base=y0+slope*(z-cz)
   lip=clip(abs(x-cx)-hw,abs(z-cz)-hl,.047)
   flange=clip(np.maximum(lip-.071,base-y),y-(base+.647),.059)
   main=blend(main,flange,.131)
   main=clip(main,np.minimum(base-y,.077-lip),.054)
   main=cut(main,clip(lip,y-roof,.079),.020)
  vol[i]=main.T
 # dual cells. Every crossed edge owns one quad, shared by its four incident cells.
 # Resolve diagonal sign ambiguities before placing dual vertices.
 for turn in range(6):
  changed=False
  for ax in range(3):
   a=np.moveaxis(vol,ax,0);g=a<0
   i,j,k=np.nonzero((g[:,:-1,:-1]==g[:,1:,1:])&(g[:,1:,:-1]==g[:,:-1,1:])&(g[:,1:,:-1]!=g[:,:-1,:-1]))
   if not len(i):continue
   changed=True
   for r,t,u in zip(i,j,k):
    patch=a[r,t:t+2,u:u+2]
    patch[np.unravel_index(np.argmin(abs(patch)),(2,2))]*=-1
  if not changed:break
 inside=vol<0
 count=np.zeros_like(inside,dtype=np.uint8);acc=np.zeros(vol.shape+(3,),F)
 faces=[]
 for ax in range(3):
  a,b=np.split(np.eye(3,dtype=int)[[(ax+1)%3,(ax+2)%3]],2)
  a=a[0];b=b[0]
  k=np.array(np.where(np.diff(inside,axis=ax))).T
  l=k.copy();l[:,ax]+=1
  A=vol[tuple(k.T)];B=vol[tuple(l.T)]
  p=k.astype(F);p[:,ax]+=A/(A-B)
  quad=[]
  for off in [0,a,a+b,b]:
   coords=tuple((k-off).T);count[coords]+=1;acc[coords]+=p
   quad.append(np.ravel_multi_index(coords,vol.shape))
  q=np.array(quad).T;q[A<0]=q[A<0,::-1];faces.append(q)
 idx=count>0
 grid=acc[idx]/count[idx,None]
 pos=grid[:,::-1]*step+V0(X,Y,Z)
 ids=np.zeros(vol.size,dtype=np.int32);ids[idx.flatten()]=np.arange(len(pos))
 faces=ids[np.vstack(faces)]
 # Short relaxation keeps the shoulders fair without rolling the squared tips.
 for iteration in range(3):
  indices=faces.ravel()
  a=pos[faces].mean(1)
  centers=np.column_stack([np.bincount(indices,np.repeat(a[:,j],4)) for j in range(3)])/np.bincount(indices)[:,None]
  strength=.5
  pos=(pos+strength*(centers-pos)).astype(F)
 # The exporter uses diagonal 0-2. Rotate concave cells to put it inside
 # the surface, retaining winding, shared edges and bilateral symmetry.
 a,b,c,d=pos[faces].transpose(1,0,2)
 bad=(np.cross(b-a,c-a)*np.cross(c-a,d-a)).sum(1)<=0
 faces[bad]=np.roll(faces[bad],1,axis=1)
 return pos,faces
def V0(x,y,z):return np.array([x[0],y[0],z[0]],F)
if __name__=='__main__':
 t=time.time()
 pos,faces=generate(float(sys.argv[1]) if len(sys.argv)>1 else .031)
 print(len(pos),len(faces),np.min(pos,0),np.max(pos,0),time.time()-t)
 np.savez(R/'Body.npz',v=pos,q=faces)








