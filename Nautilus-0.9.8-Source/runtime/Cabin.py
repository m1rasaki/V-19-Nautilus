"""Recover separate moving assemblies from the material batches in the 0.9.3 art."""
from Surface import groups,np,struct
from Fit import hull
import pickle
from collections import defaultdict
source=pickle.load(open('../airframe/Assembly.dat','rb'))
tags=defaultdict(list)
ids=defaultdict(list)
for i,(name,mat,p,q,sm,zone) in enumerate(source[1:],1):
 if zone or name.startswith(('Lid','Pylon','Pack','Bed','Structure','Picket','Well','Bay','Fan','Compressor','Trunnion','Drive','Pin','Fastener','Yoke','Index')):continue
 tag='Base'
 if name.startswith(('02 ','05 ')) or i in (5,6,756,757,758,850,851,852,889,908):tag='Hood'
 if i in (885,886,945,946):tag='Throttle'
 if 948<=i<=955:tag='Stick'
 if name in ('Flight • pedal link','Flight • pedal','Flight • pedal grip','Flight • tread'):tag='Left' if p[:,0].mean()<0 else 'Right'
 if name.startswith(('Seat •','Restraint')):tag='Chair'
 tags[mat].extend([tag]*len(p))
 ids[mat].extend([i]*len(p))

def refit(v,k):
 # Apply the inverse transpose to normals when stretching a handle or stem.
 def fit(mask,origin,delta,scale=(1,1,1)):
  v[mask,:3]=(v[mask,:3]-origin)*scale+origin+np.array(delta)
  n=v[mask,3:6]/scale
  v[mask,3:6]=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
 def slide(items,delta):v[np.isin(k,items),:3]+=np.array(delta)
 slide([354,355,358,361],[0,0,.059])
 slide([357,360],[0,-.05,-.055]) # tuck the empty seat belts behind the worn harness
 fit((k==904)|(k==905),[0,0,2.178],[0,0,0],[1,1,.41])
 slide([*range(853,859),883,884,*range(925,945)],[0,0,-.293])
 fit(k==885,[0,.722,0],[0,0,-.293],[1,1.685,1])
 slide([886,945,946],[0,.091,-.293])
 fit((k>=948)&(k<=955)&(k!=949),[0,.72,2.89],[0,.223,-.25],[.83,.81,.86])
 # The lower shaft must stay in the boot while the grip comes aft.
 m=k==949
 p=v[m,:3];n=v[m,3:6]
 old=np.array([0,.28,-.055])
 new=np.array([0,.524,-.305])
 def axes(x):
  axis=x/np.linalg.norm(x)
  return np.stack([[1,0,0],axis,np.cross([1,0,0],axis)])
 r=axes(old).T@np.diag([1,np.linalg.norm(new)/np.linalg.norm(old),1])@axes(new)
 base=np.array([0,.36,2.951])
 v[m,:3]=(p-base)@r+base
 n=n@np.linalg.inv(r).T
 v[m,3:6]=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
 slide([*range(892,904),*range(911,923)],[0,0,-.158])
def save(tag,mat,p,q):
 if mat in ('Trim','Frame','Rim','Steel','Cuff','Pad','Rubber'):
  x,y,z=p[:,:3].T
  p[:,6]=(x+.48*z)/.384
  p[:,7]=(y-.74*z+.13*x)/.384
 name=(tag+'|'+mat).encode()
 f.write(struct.pack('<iii',len(name),len(p),q.size)+name+p.astype('<f4').tobytes()+q.astype('<i4').tobytes())
def sweep(tag,mat,rings,closed=False):
 a=np.array(rings);m,n,_=a.shape
 j=np.arange(m*n).reshape(m,n)
 q=np.stack([j,np.roll(j,-1,0),np.roll(np.roll(j,-1,0),-1,1),np.roll(j,-1,1)],2)
 if not closed:q=q[:-1]
 q=q.reshape(-1,4);v=a.reshape(-1,3)
 ns=np.zeros_like(v);fn=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]])
 for h in q.T:np.add.at(ns,h,fn)
 ns/=np.maximum(1e-12,np.linalg.norm(ns,axis=1,keepdims=True))
 save(tag,mat,np.c_[v,ns,np.zeros((len(v),2))],q[:,[0,1,2,0,2,3]])
with open('Cabin.bin','wb') as f:
 for (parent,key,mat),v,q in groups():
  if key!='Deck':continue
  a=np.array(tags[mat]);assert len(a)==len(v)
  k=np.array(ids[mat])
  refit(v,k)
  # Native TacScreenRenderer (1024 x 512). Lower instruments are packed
  # counterclockwise. The spare data recess stays dark as in the trainer.
  u,w=v[:,6:].T.copy()
  if mat=='Display':v[:,6:]=np.c_[(2+1020*u)/1024,(151+359*w)/512]
  if mat=='Status':v[:,6:]=np.c_[(824-188*w)/1024,(4+140*u)/512]
  if mat=='Standby':v[:,6:]=np.c_[(1018-197*w)/1024,(2+138*u)/512]
  if mat=='Readout':v[:,6:]=np.c_[(80+408*u)/1024,(12+115*w)/512]
  # Slightly taller main unit for the 2.84:1 native raster. Keep its
  # bottom shoulder at the row of pushbuttons.
  m=(k>=568)&(k<=645)
  v[m,1]+=np.maximum(v[m,1]-1.005,0)*.105
  m=(k>=563)&(k<=567)
  v[m,1]+=np.clip((v[m,1]-.94)/.3,0,1)*np.clip((4.1-v[m,2])/.78,0,1)*.027
  # Raise the console as one assembly. Fade the offset ahead of the brow
  # and into the fixed console rails. Leave the hood, tub and handles alone.
  fixed=[688,727,728,756,757,758,773,821,822]
  panel=(k>=563)&(k<850)&~np.isin(k,fixed)
  v[panel,1]+=.082*np.clip((4.02-v[panel,2])/.52,0,1)
  v[panel,2]-=.016*np.clip((4.02-v[panel,2])/.52,0,1)
  # Keep the two switch box feet seated on the side consoles.
  foot=(k==687)|(k==772)
  v[foot,1]-=.082*np.clip((.812-v[foot,1])/.085,0,1)
  # Narrow the raised guard, countersink the bezel and age the fastener heads.
  v[k==816,0]=.402+(v[k==816,0]-.402)*.72
  v[k==816,2]+=.008
  # The new sill returns replace the old diagonal shoulder strips.
  a[np.isin(k,[691,776,756,850])]='Skip'
  assert (a[q]==a[q[:,0:1]]).all()
  if mat=='Visor':
   v[:,6:]=np.stack(np.meshgrid(np.linspace(0,1,85),np.linspace(0,1,223)),2).reshape(-1,2)
   glass=v[:,:3].reshape(223,85,3)
  for tag in np.unique(a):
   if tag=="Skip":continue
   mask=a==tag
   save(tag,mat,v[mask],(np.cumsum(mask)-1)[q[mask[q[:,0]]]])
 # Close the footwell behind the pedals and instrument bridge. The cockpit
 # camera excludes the fuselage skin, so the liner needs its own rear faces.
 def plate(x0,x1,lo,hi,z0,z1):
  corners=np.array([[x0,lo,z0],[x0,hi,z0],[x1,hi,z0],[x1,lo,z0],
                    [x0,lo,z1],[x0,hi,z1],[x1,hi,z1],[x1,lo,z1]])
  faces=[[0,1,2,3],[7,6,5,4],[4,5,1,0],[3,2,6,7],[4,0,3,7],[1,5,6,2]]
  points=corners[faces]
  n=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
  n/=np.linalg.norm(n,axis=1,keepdims=True)
  return np.c_[points.reshape(-1,3),np.repeat(n,4,axis=0),np.zeros((24,2))]
 plates=[plate(-.56,.56,.13,.19,2.15,3.63),plate(-.555,.555,.18,.92,3.585,3.625)]
 for sign in [-1,1]:
  x=sign*.347
  plates.append(plate(x-.015,x+.015,.18,.71,2.95,3.6))
  for h in range(6):
   plates.append(plate(x-.015,x+.015,.3+h*.051,.319+h*.051,3.41,3.6))
 # Sheet side cheeks under the glare shield. The angled outer return
 # covers the formerly open gap beside each upper control.
 for side in (-1,1):
  # Bend each hollow grab rail around a constant section. The endpoints
  # are the original boss centres on the moving windscreen bow.
  control=np.array([[.4592,1.6142,3.294],[.442,1.614,3.213],[.437,1.591,3.175],
                    [.467,1.530,3.161],[.572,1.330,3.135],[.601,1.291,3.146],
                    [.628,1.292,3.187],[.636,1.3055,3.2565]])
  control[:,0]*=side
  # Corner cutting keeps the endpoints fixed and rounds the bends.
  for _ in range(3):
   control=np.vstack([control[:1],np.stack([.75*control[:-1]+.25*control[1:],.25*control[:-1]+.75*control[1:]],axis=1).reshape(-1,3),control[-1:]])
  t=np.arange(18)*np.pi/9
  prev=np.array([side,.54,0.])
  rings=[]
  for pt,d in zip(control,np.gradient(control,axis=0)):
   d/=np.linalg.norm(d)
   e=prev-d*np.dot(d,prev);e/=np.linalg.norm(e);prev=e
   rings.append(pt+.012*(np.cos(t[:,None])*e-np.sin(t[:,None])*np.cross(d,e)))
  sweep('Hood','Trim',rings)
  edge=np.array([[.335,1.005],[.56,.887],[.555,1.012],[.446,1.169],[.396,1.306],[.335,1.314]])
  if side<0:edge=edge[::-1]
  edge[:,0]*=side
  rings=[]
  for depth,scale in [(3.267,.001),(3.267,.95),(3.273,1),(3.405,1),(3.41,.99),(3.41,.001)]:
   rings.append(np.c_[edge.mean(0)+scale*(edge-edge.mean(0)),np.full(len(edge),depth)])
  sweep('Mount','Cuff',rings)
  # Raised rubber edging follows the outboard line of the cheek.
  rail=edge if side>0 else edge[::-1]
  samples=rail[1:5]
  t=np.arange(12)*np.pi/6
  rings=[]
  for j,(x,y) in enumerate(samples):
   dx,dy=samples[min(j+1,3)]-samples[max(j-1,0)]
   radius=.010*np.cos(t)/np.hypot(dx,dy)
   rings.append(np.c_[x+dy*radius,y-dx*radius,3.269+.010*np.sin(t)])
  sweep('Mount','Rubber',rings)
 liner=np.vstack(plates)
 save('Mount','Rubber',liner,np.arange(len(liner)).reshape(-1,4)[:,[0,1,2,0,2,3]])
 # Rolled perimeter extrusion with a continuous inner ledge and exterior reveal.
 rail=np.vstack((glass[:,-1],glass[::-1,0])).astype(float)
 tang=np.roll(rail,-1,0)-np.roll(rail,1,0)
 across=np.cross([0,1,0],tang);across/=np.linalg.norm(across,axis=1,keepdims=True)
 def band(mat,profile):
  sweep('Hood',mat,np.stack([rail+across*x+[0,y,0] for x,y in profile],1),True)
 band('Trim',[(.019,.009),(.028,.016),(.026,.038),(.017,.046),(-.013,.046),(-.022,.037),(-.023,.014),(-.016,.009)])
 band('Rim',[(.026,.018),(.029,.019),(.029,.026),(.026,.029)])
 for tag,mat,profile in [
  ('Ram','Cuff',[(0,.001),(0,.019),(.035,.021),(.94,.021),(.95,.024),(.99,.024),(1,.017),(1,.001)]),
  ('Rod','Chrome',[(0,.001),(0,.011),(.96,.011),(.97,.016),(1,.016),(1,.001)]),
  ('Axle','Steel',[(0,.001),(0,.035),(.05,.035),(.06,.024),(.94,.024),(.95,.035),(1,.035),(1,.001)])]:
  t=np.arange(20)*np.pi/10
  sweep(tag,mat,[np.c_[r*np.cos(t),-r*np.sin(t),np.full_like(t,z)] for z,r in profile])
 # Pin bosses at the ram feet and the moving hood. Sleeve and bolt have
 # independent widths so the bolt heads stand proud on both sides.
 for side in (-1,1):
  for tag,x,y,z in [('Mount',.655,1.08,1.085),('Hood',.748,.94,1.82)]:
   for mat,radius,width in [('Cuff',.039,.038),('Steel',.025,.043),('Chrome',.013,.046)]:
    t=np.arange(20)*np.pi/10
    rings=[np.c_[np.full_like(t,side*x+offset),y+r*np.cos(t),z-r*np.sin(t)]
     for offset,r in [(-width,.001),(-width,radius*.82),(-width+.003,radius),(width-.003,radius),(width,radius*.82),(width,.001)]]
    sweep(tag,mat,rings)
 v,idx,err=hull(glass.reshape(-1,3))
 save('Collider','Visor',np.c_[v,np.zeros((len(v),5))],idx)
 print('Baked cabin, ejection shape',len(v),'vertices')
