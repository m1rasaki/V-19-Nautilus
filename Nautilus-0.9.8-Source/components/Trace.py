# Intersect a vertical line with the outermost skin at each hardware station.
def height_lookup(v,q,low,high,half,upper=True):
 cen=v[q].mean(1)
 ids=(cen[:,2]>low-.08)&(cen[:,2]<high+.08)&(abs(cen[:,0])<half+.08)
 tri=v[q[ids][:,[0,1,2,0,2,3]].reshape(-1,3)]
 tri=tri[np.argsort(tri[:,:,2].mean(1))].astype('d')
 center=tri[:,:,2].mean(1)
 a=tri[:,0];b=tri[:,1]-a;d=tri[:,2]-a
 det=b[:,0]*d[:,2]-b[:,2]*d[:,0];det[abs(det)<1e-11]=1e-11
 def h(x,z):
  p=slice(*np.searchsorted(center,[z-.076,z+.076]))
  u=((x-a[p,0])*d[p,2]-(z-a[p,2])*d[p,0])/det[p]
  t=((z-a[p,2])*b[p,0]-(x-a[p,0])*b[p,2])/det[p]
  hit=(u>=-.00001)&(t>=-.00001)&(t+u<=1.00001)
  vals=(a[p,1]+b[p,1]*u+d[p,1]*t)[hit]
  if not len(vals):raise ValueError((x,z))
  return vals.max() if upper else vals.min()
 return h
import numpy as np
