import numpy as np
from pathlib import Path
from Form import top,curve
R=Path(__file__).parent;pi=np.pi
data=[]
def mesh(name,mat,v,f,smooth=True,zone=''):
 v=np.asarray(v).reshape(-1,3);f=np.asarray(f)
 data.append((name,mat,v,f,smooth,zone))
def grid(name,mat,P,reverse=False,wrap=False,smooth=True,zone=''):
 P=np.asarray(P)
 n,m=P.shape[:2];ind=np.arange(n*m).reshape(n,m)
 i=ind[:-1,:] if wrap else ind[:-1,:-1];j=(i+1)%m+(i//m)*m
 f=np.stack((i,j,j+m,i+m),-1).reshape(-1,4)
 mesh(name,mat,P,f[:,::-1] if reverse else f,smooth,zone)
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def pipe(name,mat,line,rad,n=10,zone=''):
 line=np.array(line,float);t=unit(np.gradient(line,axis=0));d=np.eye(3)[np.argmin(np.max(np.abs(t),axis=0))]
 u=unit(np.cross(t,d));w=np.cross(t,u)
 ring=np.arange(n)*2*pi/n;arr=np.array(rad).reshape(-1,1,1)
 grid(name,mat,line[:,None,:]+arr*(u[:,None,:]*np.cos(ring)[None,:,None]+w[:,None,:]*np.sin(ring)[None,:,None]),wrap=True,zone=zone)
def lathe(name,mat,center,axis,profile,n=64,zone=''):
 c=np.array(center,float);d=unit(np.array(axis,float));u=unit(np.cross(d,np.eye(3)[np.argmin(abs(d))]));w=np.cross(d,u)
 t=np.arange(n)*2*pi/n;vectors=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w
 grid(name,mat,np.array([c+k*d+r*vectors for k,r in profile]),wrap=True,zone=zone)
def disk(name,mat,c,d,r,h,n=48,zone=''):
 lathe(name,mat,c,d,[(0,.001),(0,.96*r),(.06*h,r),(.92*h,r),(h,.96*r),(h,.001)],n,zone)
def dome(name,mat,c,r,zone=''):
 u=np.linspace(-pi/2+.002,pi/2-.002,25)
 lathe(name,mat,c,[0,0,1],[(r*np.sin(t),r*np.cos(t)) for t in u],56,zone)
body=np.load(R/'Body.npz');mesh('01   Nautilus • continuous shell','Shell',body['v'],body['q'])
# recessed canopy, base ring and swept windscreen. Width and height taper independently.
exec((R/'Canopy.py').read_text(encoding='utf8'))
# gimballed outlets, nested rings, corrosion-resistant shroud
for side,x,y,z,r in [('Port',-2.32,.46,-2.86,.541),('Starboard',2.32,.46,-2.86,.541),('Central',0,.36,-5.398,.518)]:
 c=np.array([x,y,z]);axis=[0,0,-1];zone='Gimbal '+side
 # Hollow elbow, continuous quarter-round backed by a recessed annular throat
 sphere=[(r*np.sin(w),r*np.cos(w)) for w in np.linspace(-pi/2+.001,.335,31)]
 lathe('Bearing race • '+side,'Steel',c,axis,sphere+[(.20,r*.908),(.204,r*.838),(.192,r*.811)],80,zone)
 lathe('Swivel collar • '+side,'Steel',c,axis,[(.105,r*.966),(.161,r*.989),(.308,r*.982),(.327,r*.969),(.338,r*.895)],80,zone)
 lathe('Ceramic • '+side,'Throat',c,axis,[(.32,r*.918),(.61,r*.887),(.894,r*.758),(.906,r*.744),(.896,r*.696),(.68,r*.804),(.38,r*.797)],80,zone)
 lathe('Thrust liner • '+side,'Recess',c,axis,[(.427,r*.838),(.38,r*.787),(.22,r*.771),(.134,r*.669),(.117,.001)],80,zone)
 lathe('Central cone • '+side,'Blade',c,axis,[(.12,.176),(.29,.164),(.4,.114),(.495,.024),(.496,.001)],48,zone)
 # Interlocking petal sections, with rounded returns at the hot end.
 for q in range(16):
  theta=np.linspace((q+.022)*pi/8,(q+.978)*pi/8,7)
  path=[(.34,.93),(.366,.969),(.435,.972),(.696,.903),(.86,.817),(.888,.789),(.893,.766),(.885,.746)]
  grid('Petal • '+side,'Petal' if q%2==0 else 'Inconel',[[c+[r*radius*np.cos(t),r*radius*np.sin(t),-depth] for t in theta] for depth,radius in path],True,zone=zone)
 lathe('Seal • '+side,'Band',c,axis,[(.237,.975*r),(.244,1.007*r),(.267,1.007*r),(.274,.975*r)],80,zone)

 for s in [-1,1]:
  a=[s,0,0];p=c+np.array([s*r*.784,0,0])
  # clevis side cheeks span the pivot gap and key into the leading socket wall
  path=np.linspace(.0,.68,23)
  t=np.arange(40)*2*pi/40
  grid('Yoke • '+side,'Cuff',[c+np.stack([s*(r+.055+(.033+.023*k)*np.cos(t)),(.172+.154*k)*np.sin(t),np.full_like(t,k)],axis=-1) for k in path],reverse=s<0,wrap=True)
  lathe('Trunnion • '+side,'Cuff',p,a,[(0,.235),(.104,.232),(.149,.198),(.15,.159),(.128,.148),(.13,.007)],48)
  disk('Drive • '+side,'Steel',p+np.array(a)*.129,a,.122,.024,40)
  lathe('Index ring • '+side,'Band',p,a,[(.146,.18),(.154,.18),(.154,.166),(.146,.166)],48)
  disk('Pin • '+side,'Blade',p+np.array(a)*.15,a,.065,.018,12)
  for j in range(6):
   ang=j*pi/3
   disk('Fastener • '+side,'Recess',p+np.array([s*.15,.096*np.sin(ang),.096*np.cos(ang)]),a,.012,.005,8)

for s in [-1,1]:
 c=[s*1.91,.573,1.555]
 disk('Fan • backplate','Recess',c,[0,0,1],.569,.041)
 # Rounded intake duct liner matches the section of the opening.
 def sp(a):return np.sign(a)*np.abs(a)**(2/2.32)
 path=[]
 for along,offset in [(1.57,.022),(1.61,-.004),(1.76,-.005),(1.856,-.007),(1.872,.006)]:
  t=(along-1.42)/.9
  path.append([(s*1.91+(.45+.071*t+offset)*sp(np.cos(ang)),.573+(.4+.074*t+offset)*sp(np.sin(ang)),along) for ang in np.arange(80)*2*pi/80])
 grid('Compressor shroud','Throat',path,True,True)
 lathe('Fan • spinner','Steel',c,[0,0,1],[(.038,.137),(.112,.136),(.198,.116),(.287,.058),(.31,.008)],48)
 for j in range(21):
  r=np.linspace(.125,.491,11)[:,None];u=np.linspace(0,1,6)[None,:]
  a=(pi*2/21)*(j+.92*u+s*(r-.3)*2.24)
  grid('Fan • stator','Blade',np.stack((s*1.91+r*np.cos(a),.573+.903*r*np.sin(a),np.broadcast_to(1.638+.062*u+.024*np.sin(pi*u),a.shape)),axis=-1),True)
# Soft rectangular sections lofted up through cockpit furniture.
def furnishing(name,mat,stations):
 a=np.arange(48)*2*pi/48
 shape=lambda u:np.sign(u)*abs(u)**.4
 grid(name,mat,[[[x+w*i,y,z+d*j] for i,j in zip(shape(np.cos(a)),shape(np.sin(a)))] for y,x,z,w,d in stations],reverse=True,wrap=True)
furnishing('Aft pressure bulkhead','Trim',[(.18,0,1.48,.42,.52),(1.02,0,1.48,.478,.56),(1.229,0,1.426,.456,.541),(1.266,0,1.413,.437,.522),(1.285,0,1.401,.382,.476),(1.291,0,1.411,.001,.001)])
furnishing('Seat • shell','Trim',[(.16,0,2.51,.339,.434),(.431,0,2.52,.367,.439),(.506,0,2.532,.344,.414),(.511,0,2.46,.001,.001)])
furnishing('Seat • back','Pad',[(.44,0,2.299,.322,.148),(.949,0,2.163,.343,.145),(1.302,0,2.111,.321,.142),(1.388,0,2.088,.243,.131),(1.401,0,2.08,.001,.001)])
furnishing('Seat • head restraint','Trim',[(1.324,0,2.067,.179,.121),(1.379,0,2.065,.201,.163),(1.619,0,2.039,.19,.163),(1.655,0,2.034,.157,.126),(1.663,0,2.03,.001,.001)])
for sign in [-1,1]:
 furnishing('Console','Trim',[(.18,sign*.456,2.867,.117,1.114),(.626,sign*.467,2.83,.115,1.094),(.648,sign*.462,2.83,.108,1.047),(.649,sign*.46,2.83,.001,.001)])
 pipe('Restraint • webbing','Harness',[[sign*x,y,z] for x,y,z in [(.155,1.305,2.02),(.171,1.354,2.221),(.195,1.28,2.27),(.206,.932,2.307),(.139,.685,2.397),(.072,.56,2.417)]],.026)
 pipe('Seat rail','Steel',[[sign*.267,.438,2.136],[sign*.259,1.262,1.935],[sign*.208,1.414,1.952],[sign*.146,1.47,2.02]],.023)
exec((R/'Systems.py').read_text(encoding='utf-8'))
def dump():
 import pickle
 with (R/'Assembly.dat').open('wb') as f:pickle.dump(data,f,protocol=4)
 print(len(data),'components',sum(len(m[3]) for m in data),'quads')
if __name__=='__main__':dump()

