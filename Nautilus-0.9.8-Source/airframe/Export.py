from pathlib import Path
import pickle, numpy as np,struct
from PIL import Image,ImageDraw
from Livery import coating
from Motion import joint
parts=pickle.loads(Path('Assembly.dat').read_bytes())
_,_,v,f,*_=parts[0]
def parents(p):
 x,y,z=p.T;t=abs(x);r=np.full(len(x),'',dtype='U28')
 r[z>1]='cockpit_R';r[z>3.49]='cockpit_F';r[z>5.53]='nose';r[z< -1.59]='fuselage_R';r[z< -3.44]='tail'
 for s,side in [(-1,'L'),(1,'R')]:
  wing=(s*x>1.21)&(z> -3.22)&(z<2.7)
  r[wing]='wingroot_F'+side;r[wing&(z<-.67)]='wingroot_R'+side
  r[wing&(t>2.89)]='wing1_'+side;r[wing&(t>3.88)]='wing2_'+side;r[wing&(t>5.55)]='wingtip_'+side
  flap=wing&(t>3.06)&(t<5.89)&(z< -1.916)
  r[flap&(t<4.23)]='flap_'+side+'_visible';r[flap&(t>=4.23)]='aileron_'+side+'_visible'
  r[(s*x>2.1)&(z< -5.98)&(y<1.52)]='elevator_'+side+'_visible'
  fin=(s*x>1.1)&(z< -3.32)&(y>1.54)
  r[fin]='vstab1' if s<0 else 'vstab2'
  r[fin&(z< -5.94)]='rudder_visible'
 return r
# Straighten paired boundaries in the undeformed mesh before projecting any marking.
where=parents(v[f].mean(1))
e=np.stack([f,np.roll(f,-1,1)],2).reshape(-1,2)
k=np.argsort(e.min(1).astype('int64')*len(v)+e.max(1))
pair=k.reshape(-1,2)
visible=np.char.endswith(where,'_visible')
border=pair[(where[pair[:,0]//4]!=where[pair[:,1]//4])&visible[pair//4].any(1)]
ix=np.unique(e[border[:,0]])
u=v[ix].copy()
for axis,line,cond in [(2,-1.916,abs(u[:,0])>3),(2,-5.94,u[:,1]>1.54),(2,-5.98,(u[:,1]<1.54)&(abs(u[:,0])>2))]+[(0,x,u[:,2]>-3) for x in [3.06,4.23,5.89]]+[(0,2.10,u[:,2]<-5.85)]:
 target=np.sign(u[:,0])*line if axis==0 else np.full(len(u),line)
 delta=target-u[:,axis]
 cut=cond&(abs(delta)<.023)
 u[cut,axis]+=delta[cut]*.92
v[ix]=u
parts[0]=(parts[0][0],'Shell',v,f,True,'')
Path('Assembly.dat').write_bytes(pickle.dumps(parts,protocol=4))
sheer,col,uv=coating(v,f[:,::-1])
uv=uv[:,::-1]
ink=np.array(Image.open('Inlay.png').convert('RGBa'))
X,Y,Z=v.T
def palette(which):
 rgb=np.power(col,1/2.2)*255
 if which=='Factory':return rgb
 metal=(rgb.mean(1)>48)&(rgb.mean(1)<162)&(rgb[:,2]>rgb[:,0])
 gray=rgb.mean(1)
 colors=np.array([1.04,1.08,1.12])
 rgb[metal]=((gray[:,None]*.8+31)*colors)[metal]
 return rgb
pal=[palette(n) for n in ['Factory','BDF']]
tex=[np.zeros((4096,4096,3),np.uint8) for _ in pal]
idx=np.arange(len(f));x=(idx%585)*7;y=(idx//585)*7
for a in range(1,6):
 for b in range(1,6):
  u=(a-1)*.25;t=(b-1)*.25
  weights=np.array([(1-u)*(1-t),u*(1-t),u*t,(1-u)*t],np.float32)
  coord=np.einsum('ijk,j->ik',uv,weights)
  ui=np.clip(coord[:,0]*4096,0,4094.999);vi=np.clip((1-coord[:,1])*4096,0,4094.999)
  i=ui.astype(int);j=vi.astype(int);du=(ui-i)[:,None];dv=(vi-j)[:,None]
  c=(1-dv)*((1-du)*ink[j,i]+du*ink[j,i+1])+dv*((1-du)*ink[j+1,i]+du*ink[j+1,i+1])
  h=np.abs(sheer[f]@weights)<.026
  for m,rgb in enumerate(pal):
   base=np.einsum('ijk,j->ik',rgb[f],weights)
   base[h]=[198,207,201]
   tex[m][y+b,x+a]=np.clip(base*(1-c[:,3:4]/255)+c[:,:3],0,255)
for name,buf in zip(['Factory','BDF'],tex):
 view=buf[:4095,:4095].reshape(585,7,585,7,3)
 view[:,0]=view[:,1];view[:,6]=view[:,5];view[:,:,:,0]=view[:,:,:,1];view[:,:,:,6]=view[:,:,:,5]
 Image.fromarray(buf).save(name+'.png',compress_level=1)
def norms(p,q):
 n=np.cross(p[q[:,2]]-p[q[:,0]],p[q[:,3]]-p[q[:,1]])
 a=np.zeros_like(p,dtype=float)
 for j in range(4):np.add.at(a,q[:,j],n)
 return a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-10)
groups={}
def add(par,label,mat,p,n,coords,q,pivot=(0,0,0)):
 p=p.copy();n=n.copy()
 w=(abs(p[:,0])>2.95)&(p[:,2]>-3.18)
 p[w,0]+=np.sign(p[w,0])*(abs(p[w,0])-2.95)*.53
 n[w,0]/=1.53;n[w]/=np.maximum(1e-8,np.linalg.norm(n[w],axis=1,keepdims=True))
 k=(par,label,mat,tuple(pivot))
 groups.setdefault(k,[]).append((np.column_stack([p,n,coords]).astype('<f4'),q))
ns=norms(v,f)
# Limit the change in normals to each continuous, low curvature patch.
for _ in range(2):
 adj=np.zeros_like(ns)
 for i in range(4):
  a,b=f[:,i],f[:,(i+1)%4]
  w=np.clip((np.einsum('ij,ij->i',ns[a],ns[b])-.953)/.045,0,1)[:,None]
  np.add.at(adj,a,(ns[b]-ns[a])*w)
 ns+=adj*.161;ns/=np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),1e-10)
# Pair shell edges across articulation cuts. Return each lip toward the section mid-plane.
edges=np.stack([f,np.roll(f,-1,axis=1)],2).reshape(-1,2)
idx=np.argsort(edges.min(1).astype(np.int64)*len(v)+edges.max(1))
a,b=idx[::2],idx[1::2]
assert (np.sort(edges[a],1)==np.sort(edges[b],1)).all()
loc=where[np.arange(len(edges))//4]
mv=np.char.endswith(loc,'_visible')
mask=(loc[a]!=loc[b])&(mv[a]|mv[b])
border=np.r_[a[mask],b[mask]]
for parent in np.unique(loc[border]):
 ids=border[loc[border]==parent]
 e=edges[ids]
 v0=v[e];inner=v0.copy()
 x0,y0,z0=inner.transpose(2,0,1);t0=np.abs(x0)
 wing=z0>-3
 mid=np.interp(t0,[3,4.23,5.42,6.07],[.448,.466,.59,.75])
 tail=np.interp(t0,[1.89,2.86,3.26],[1.169,1.351,1.391])
 fin=(~wing)&(y0>1.46)&(t0<2.48)
 fy=np.clip((y0-.41)/2.38,0,1)
 x0[fin]=(np.sign(x0)*(1.236+.978*fy+.079*np.sin(np.pi*fy)))[fin]
 y0[~fin]=np.where(wing,mid,tail)[~fin]
 inner+=.025*(inner-v0)
 verts=np.concatenate([v0[:,::-1],inner],1).reshape(-1,3)
 quads=np.arange(len(verts)).reshape(-1,4)
 add(parent,'Return','Throat',verts,norms(verts,quads),np.zeros((len(verts),2)),quads)

for par in np.unique(where):
 ids=np.where(where==par)[0];q=f[ids];points=q.flatten()
 U=(x[ids,None]+[1.5,5.5,5.5,1.5])/4096;V=1-(y[ids,None]+[1.5,1.5,5.5,5.5])/4096
 add(par,'Skin','Shell',v[points],ns[points],np.stack([U,V],2).reshape(-1,2),np.arange(len(points)).reshape(-1,4))
exec(Path('Refit.py').read_text(encoding='utf-8-sig'),globals())
for name,mat,p,q,sm,zone in parts[1:]:
 mid=p.mean(0);side='L' if mid[0]<0 else 'R'
 par='';label='Detail';pivot=(0,0,0)
 if zone.startswith('Gimbal'):
  key=zone.split()[1];label='Vector'+dict(Port='L',Starboard='R',Central='C')[key]
  par='tail' if key=='Central' else 'wingroot_F'+side
  pivot=(0,.36,-5.398) if key=='Central' else (-2.32 if side=='L' else 2.32,.46,-2.86)
 elif zone:label='Gear'+zone;pivot=joint(zone)[0];par='cockpit_R' if zone[0]=='F' else 'wingroot_R'+side
 elif name.startswith('Lid'):
  i=int(name[-1]);label=name;pivot=((1 if i%2 else -1)*.441,1.601,-2.895+(i//2-1)*.529)
 elif name.startswith('Pylon'):
  label='Pylon';par=('wing1_' if abs(mid[0])<3.85 else 'wing2_')+side
 elif name.startswith(('Pack','Bed')):label='Bed' if name.startswith('Bed') else 'Pack';pivot=(0,1.05,-2.895)
 elif name.startswith('Structure'):
  label='Frame';par=parents(mid[None,:])[0].replace('_visible','')
  if par.startswith(('aileron','flap')):par=('wing2_' if abs(mid[0])>4.23 else 'wing1_')+side
  if par=='rudder':par='vstab1' if side=='L' else 'vstab2'
 elif name.startswith('Picket'):label='Array'
 elif name.startswith(('Well','Bay')):label='Well';par='cockpit_R' if mid[2]>1 else 'wingroot_R'+side
 elif name.startswith(('Fan','Compressor')):
  par='wingroot_F'+side
  if name.startswith('Fan') and 'backplate' not in name:label='Rotor';pivot=(-1.91 if side=='L' else 1.91,.573,1.555)
 elif name.startswith(('Trunnion','Drive','Pin','Fastener','Yoke','Index')):par='tail' if mid[2]<-4 else 'wingroot_F'+side
 else:par='cockpit_R';label='Deck'
 coords=np.zeros((len(p),2))
 if mat in ('Display','Standby','Readout','ConsoleL','ConsoleR','Keys0','Keys1','Keys2','Keys3','DeckL','DeckR','Status'):coords=(p[:,:2]-p[:,:2].min(0))/np.ptp(p[:,:2],axis=0)
 if not sm and label not in ('Frame','Deck'):
  pts=q.ravel();p=p[pts];coords=coords[pts];q=np.arange(len(pts)).reshape(-1,4)
 add(par,label,mat,p,norms(p,q),coords,q,pivot)
exec(Path('HardSurface.py').read_text(encoding='utf-8-sig'),globals())
from Aft import build_aft
build_aft(add,norms)
with open('Nautilus.meshdata','wb') as out:
 out.write(struct.pack('<i',len(groups)))
 for (par,label,mat,pivot),pieces in groups.items():
  n=0;faces=[]
  for pts,q in pieces:faces.append(q[:,[0,1,2,0,2,3]]+n);n+=len(pts)
  name='|'.join([par,label,mat]).encode();tri=np.vstack(faces).astype('<i4')
  out.write(struct.pack('<iii3f',len(name),n,tri.size//3,*pivot));out.write(name)
  for pts,q in pieces:out.write(pts.tobytes())
  out.write(tri.tobytes())
im=Image.new('RGBA',(512,512));d=ImageDraw.Draw(im)
vv=v.copy();vv[:,0]+=np.sign(X)*np.maximum(abs(X)-2.95,0)*.53*(Z>-3.18)
for p in vv[f]:d.polygon([(256+float(a)*31,256-float(c)*31) for a,b,c in p],fill='white')
im.resize((128,128),Image.Resampling.LANCZOS).save('Plan.png')
print('Mesh groups',len(groups),np.unique(where))
