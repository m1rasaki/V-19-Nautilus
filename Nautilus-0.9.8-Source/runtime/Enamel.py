"""Seamless deck finishes. Dimensions in metres, 384 mm per repeat."""
import numpy as np
from PIL import Image
rng=np.random.default_rng(19098)
N=512
def grain(scale):
 a=rng.normal(size=(scale,scale))
 y,x=np.indices((N,N))*scale/N
 i,j=(x.astype(int),y.astype(int))
 u=x-i;v=y-j
 return (a[j,i]*(1-u)+a[j,(i+1)%scale]*u)*(1-v)+(a[(j+1)%scale,i]*(1-u)+a[(j+1)%scale,(i+1)%scale]*u)*v
def save(name,a):
 Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(name+'.png')
fine=grain(512)
pits=grain(220)
cloud=grain(7)+grain(21)*.55+grain(75)*.32
chips=np.clip((grain(135)+.35*fine+.34*cloud-2)*2.2,0,1)
c=202+fine*11+pits*12+cloud*9+chips*60
save('Enamel',np.stack((c,c,c),2))
h=(fine*.55+pits)*.1+chips*.35
def dif(axis):return (np.roll(h,1,axis)-np.roll(h,-1,axis))*.5
save('Peen',np.stack((128+127*dif(1),128+127*dif(0),np.full_like(h,255)),2))
