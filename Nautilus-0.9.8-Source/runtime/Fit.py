"""Bake low-poly convex damage hulls in aircraft coordinates (metres)."""
from Surface import groups,np,struct
def hull(cloud):
 # Greedy farthest-outside point. Only new facets need a support query.
 p=np.unique(cloud.astype(float).round(4),axis=0)
 a,b=p[:,2].argmin(),p[:,2].argmax()
 c=np.linalg.norm(np.cross(p-p[a],p[b]-p[a]),axis=1).argmax()
 d=abs((p-p[a])@np.cross(p[b]-p[a],p[c]-p[a])).argmax()
 mid=p[[a,b,c,d]].mean(0)
 faces={}
 def insert(i,j,k):
  n=np.cross(p[j]-p[i],p[k]-p[i]);length=np.linalg.norm(n)
  assert length>1e-11
  n/=length
  if n@(mid-p[i])>0:j,k=k,j;n=-n
  v=p@n;h=v[i];index=v.argmax()
  faces[i,j,k]=(v[index]-h,index,n,h)
 for q in [(a,b,c),(a,b,d),(a,c,d),(b,c,d)]:insert(*q)
 while len(faces)<218:
  err,k,_,_=max(faces.values(),key=lambda e:e[0])
  if err<.004:break
  ring=set()
  for f,(_,_,n,h) in list(faces.items()):
   if n@p[k]-h<=1e-11:continue
   del faces[f]
   for i,j in zip(f,f[1:]+f[:1]):
    if (j,i) in ring:ring.remove((j,i))
    else:ring.add((i,j))
  for i,j in sorted(ring):insert(i,j,k)
 ids,indices=np.unique(list(faces),return_inverse=True)
 assert len(ids)*2-4==len(faces)
 return p[ids].astype('<f4'),indices.astype('<i4'),max(e[0] for e in faces.values())
def bake():
 parts={};fan={};jets={}
 for (par,key,mat),v,q in groups():
  p=v[:,:3]
  if key=='Skin':parts[par.replace('_visible','') or 'Nautilus']=p
  if key=='Deck' and mat=='Visor':glass=p
  if key=='Tooling' and mat=='Throat' and par.startswith('wingroot'):fan[par[-1]]=p
  if key=='Rotor' and mat=='Blade':parts['intake_'+par[-1]]=p
  if key.startswith('Vector'):jets.setdefault(key[-1],[]).append(p)
 for side in 'LR':
  name='intake_'+side
  parts[name]=np.vstack([parts[name],fan[side]])
  key='wingroot_F'+side
  p=parts[key];x,y,z=p.T
  parts[key]=p[~((z>1.53)&(y>0)&(abs(x)>1.32))]
  key='cockpit_'+('R' if side=='L' else 'F')
  parts[key]=np.vstack((parts[key],glass[(glass[:,2]<3.49)==(side=='L')]))
  parts['wingroot_R'+side+'#exit']=np.vstack(jets[side])
 parts['nozzle_main']=np.vstack(jets['C'])
 p=parts.pop('rudder')
 parts['rudder']=p[p[:,0]<0];parts['rudder#R']=p[p[:,0]>0]
 p=parts.pop('tail');x,y,z=p.T
 parts['tail']=p[abs(x)<1.05]
 for sign,side in [(-1,'L'),(1,'R')]:
  parts['tail#boom'+side]=p[(sign*x>=1.02)&(sign*x<1.86)]
  parts['tail#plane'+side]=p[sign*x>=1.83]
 with open('Hulls.bin','wb') as f:
  for key,p in parts.items():
   v,idx,err=hull(p)
   print(key,len(v),round(err*1000,1))
   f.write(key.encode()+b'\0'+struct.pack('<ii',len(v),idx.size)+v.tobytes()+idx.tobytes())
if __name__=='__main__':bake()
