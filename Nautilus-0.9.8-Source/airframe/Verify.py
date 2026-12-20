import numpy as np, pickle,struct
from pathlib import Path
for path in ['../components/Assembly.dat','Assembly.dat']:
 p=pickle.load(open(path,'rb'));v=p[0][2];f=p[0][3];v[:,0]+=np.sign(v[:,0])*np.maximum(abs(v[:,0])-2.95,0)*.53*(v[:,2]>-3.18)
 print(path,len(f),np.ptp(v,0))
 if path.startswith('..'):continue
 edges=np.sort(np.stack((f,np.roll(f,1,1)),2).reshape(-1,2),1)
 print('non-2',sum(np.unique(edges[:,0].astype('int64')*len(v)+edges[:,1],return_counts=True)[1]!=2))
with open('Nautilus.meshdata','rb') as stream:
 count=0;bad=0
 for i in range(struct.unpack('<i',stream.read(4))[0]):
  l,n,t,*pivot=struct.unpack('<iii3f',stream.read(24))
  name=stream.read(l).decode()
  p=np.frombuffer(stream.read(n*32),'<f4').reshape(-1,8)
  tri=np.frombuffer(stream.read(t*12),'<i4').reshape(-1,3)
  assert np.isfinite(p).all() and tri.max()<n and tri.min()>=0
  if '|Tooling|' in name:count+=len(tri)
  if '|Skin|' in name:
   assert p[:,6:].min()>0 and p[:,6:].max()<1
   bad+=sum(np.linalg.norm(p[:,3:6],axis=1)<.99)
 print('Tooling triangles',count,'Bad shell normals',bad)
