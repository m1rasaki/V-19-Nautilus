"""Draw the Nautilus front elevation from the shipped mesh at 4x sample density."""
from Surface import np,groups
from PIL import Image,ImageFilter
W,H=1600,400
Z=np.full(W*H,-20.,np.float32)
def raster(tri):
 # Clip pixel bounds before enumerating sample points in each triangle.
 lo=np.maximum(np.ceil(tri[:,:,:2].min(1)),0).astype(int)
 hi=np.minimum(np.floor(tri[:,:,:2].max(1)),[W-1,H-1]).astype(int)
 size=np.maximum(0,hi-lo+1)
 count=size.prod(1)
 idx=np.repeat(np.arange(len(tri)),count)
 if not len(idx):return
 j=np.arange(len(idx))-(np.cumsum(count)-count)[idx]
 x=lo[idx,0]+j%size[idx,0];y=lo[idx,1]+j//size[idx,0]
 a,b,c=tri.transpose(1,0,2);b=b-a;c=c-a
 det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 safe=abs(det)>1e-6;det[~safe]=1
 dx=x-a[idx,0];dy=y-a[idx,1]
 u=(dx*c[idx,1]-dy*c[idx,0])/det[idx]
 v=(dy*b[idx,0]-dx*b[idx,1])/det[idx]
 mask=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)&safe[idx]
 depth=a[idx,2]+u*b[idx,2]+v*c[idx,2]
 np.maximum.at(Z,(y*W+x)[mask],depth[mask])
for (parent,part,mat),v,q in groups():
 if part not in ('Skin','Tooling','Array','Detail','Pylon','Return') and mat!='Visor':continue
 xyz=v[:,:3].copy()
 xyz[:,0]=799.5-xyz[:,0]*82
 xyz[:,1]=249-xyz[:,1]*82
 for i in range(0,len(q),1600):raster(xyz[q[i:i+1600]])
z=Z.reshape(H,W)
z=np.maximum(z,z[:,::-1])
edge=np.zeros_like(z)
for axis in (0,1):
 for sign in (-1,1):
  dz=z-np.roll(z,sign,axis)
  edge=np.maximum(edge,np.where(dz>.17,1,np.where(dz>.073,.5,0)))
a=Image.fromarray((edge*255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
im=Image.new('RGBA',(W,H),'white')
im.putalpha(a)
im.resize((800,200),Image.Resampling.LANCZOS).save('Elevation.png')
