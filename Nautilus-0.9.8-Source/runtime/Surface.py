import numpy as np, struct
def groups():
 with open('../airframe/Nautilus.meshdata','rb') as f:
  for i in range(struct.unpack('<i',f.read(4))[0]):
   l,n,m,*pivot=struct.unpack('<iii3f',f.read(24))
   k=f.read(l).decode().split('|')
   p=np.fromfile(f,'<f4',n*8).reshape(n,8)
   q=np.fromfile(f,'<i4',m*3).reshape(m,3)
   yield k,p,q
if __name__=='__main__':
 for (par,key,mat),v,q in groups():
  if key in ('Skin','Deck','Tooling','VectorC','VectorL','Detail','Rotor'):
   p=v[:,:3];print(par,key,mat,len(p),p.min(0).round(3),p.max(0).round(3))
