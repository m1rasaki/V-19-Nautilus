import numpy as np,pickle
from PIL import Image
from pathlib import Path
v,f=pickle.load(open('Assembly.dat','rb'))[0][2:4]
M=4096
rgb=[np.array(Image.open(n+'.png')) for n in ['Factory','BDF']]
normal=np.full((M,M,3),255,np.uint8);orm=np.zeros((M,M,4),np.uint8)
def sat(x):return np.clip(x,0,1)
def fall(x,w=.018):return sat(.5-x/w)
def sdf(x,z,w,h,r=.057):
 a=abs(x)-w+r;b=abs(z)-h+r
 return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def evaluate(X,y,z):
 x=abs(X)
 # Signed outlines in aircraft coordinates. Areas around hot joints stay unpainted.
 tail=np.maximum(-z-6.5,z+3.95)
 aft=sat((-z-3.75)*2.0)
 tube=np.maximum(x-.695-.07*(y-.46),z+4.79+.155*x)
 tube=np.maximum(tube,.29-y-.22)
 fin=np.maximum.reduce([1.12-x,x-2.52,tail])
 boot=np.maximum(fin,y-1.646-.062*(z+5.35))
 fb=np.maximum(boot,1.49-y+.062*(z+5.35))
 bridge=np.maximum.reduce([x-.78,-z-5.08,z+3.854,.825-y])
 shield=np.maximum.reduce([abs(x-2.263)-.736,-z-3.05,z+2.04,-.225-y])
 seam=np.minimum.reduce([abs(tube),abs(bridge),abs(fb),abs(shield)])
 # service door outlines, structural joints, control hinge rebates
 seam=np.minimum(seam,np.maximum(abs(sdf(X,z+4.336,.455,.299,.06)),.91-y))
 seam=np.minimum(seam,np.maximum(abs(sdf(X,z+2.91,.664,.942,.096)),1.32-y))
 seam=np.minimum(seam,np.maximum(abs(sdf(x-2.04,z+.49,.347,.615,.105))+.08,1.054-y))
 seam=np.minimum(seam,np.maximum(abs(sdf(x-1.968,z-1.164,.222,.266,.045)),1.092-y))
 seam=np.minimum(seam,np.maximum.reduce([abs(x-.962-.11*(z+4.86)),z+3.78,-z-5.7,.295-y]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z+5.94),1.55-y,1.23-x]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z+5.98),2.12-x,y-1.53]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z+1.916),3.06-x,x-5.89]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z+.17*x+.445),2.95-x,x-5.39]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z+1.63-.08*(x-2)),1.47-x,x-2.833,.55-y]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z-1.902+.183*(x-1.91)-.168*(y-.574)),1.32-x,x-2.72]))
 seam=np.minimum(seam,np.maximum.reduce([abs(z-5.275+.19*y),x-.86]))
 # Graded thermal panels and embossed lips
 hot=fall(tube)+fall(shield);trim=fall(fb)
 cap=fall(bridge)*(1-fall(tube))
 edge=np.exp(-(seam/.009)**2)
 bevel=np.exp(-((seam-.015)/.007)**2)
 # Fine spray grain in physical space, without per-face randomness
 noise=np.sin(X*233+y*139-z*115)*np.cos(z*169+y*317+X*130)
 pearl=np.sin(43*X+51*z+17*y)*np.sin(41*y+38*z)
 channels=.009*noise+.006*pearl
 # Aligned brushing across nozzle shields
 brush=np.sin(z*247+x*11)*.016*hot
 metal=.087+.44*hot+.305*trim+.19*cap+.08*bevel
 gloss=.338+.035*(y>.19)-.018*hot+.043*trim+.045*cap-.153*edge+.035*bevel+channels+brush
 gloss+=.019*np.sin(2.9*z+.66*x)*np.cos(x*4.2+y*3)
 height=-.00148*edge+.00029*bevel+.000081*noise+.00003*pearl
 shade=1-.31*edge+.073*bevel+channels*.41-.079*cap-.40*trim
 # aft alloy collar and fairing insulation
 boundary=fall(np.maximum(tube,z+5.081),.02)
 heat=fall(tube)*.86
 fair=fall(np.maximum.reduce([z+4.135,1.88-x,y-1.47,1.20-y]))*.084
 shade-=fair
 # heat shield perimeter and base flange
 channel=abs(np.maximum(x-.63,z+4.856+.155*x))
 shade+=.135*fall(channel-.011,.011)*fall(.27-y)
 shade-=.16*fall(abs(channel-.031)-.008)*fall(.27-y)
 rivet=np.hypot(x-.398,abs(z+4.336)-.232)
 shade-=.28*fall(rivet-.014)*fall(.891-y)
 shade+=.17*fall(rivet-.007,.006)*fall(.891-y)
 shade-=.135*fall(np.maximum.reduce([abs(x-1.36)-.17,z+5.415,y-.808]))
 # keep the tip of the boom consistent with the paint on the fin root
 shade-=.085*fall(np.maximum.reduce([z+5.659,y-1.16,1.144-x,1.779-x-.5]))
 shade-=.115*fall(np.maximum.reduce([z+4.38,x-1.73,y-.8]))
 return shade,heat,boundary,metal,gloss,height
for start in range(0,len(f),8000):
 idx=np.arange(start,min(len(f),start+8000));a=idx%585*7;b=idx//585*7
 u=np.linspace(0,1,5,dtype='f')[None,None,:,None];w=u.transpose(0,2,1,3)
 p0,p1,p2,p3=[v[f[idx,i]][:,None,None,:] for i in range(4)]
 P=(p0*(1-u)+p1*u)*(1-w)+(p3*(1-u)+p2*u)*w
 shade,heat,boundary,metal,gloss,h=evaluate(*np.moveaxis(P,-1,0))
 def slope(axis):
  return np.gradient(h,axis=axis)/np.maximum(.004,np.linalg.norm(np.gradient(P,axis=axis),axis=-1))
 dx=-slope(2);dy=slope(1)
 yy=b[:,None,None]+np.arange(1,6)[None,:,None];xx=a[:,None,None]+np.arange(1,6)[None,None,:]
 normal[yy,xx,0]=np.clip(np.round(127.5+dx*127.5),0,255)
 normal[yy,xx,1]=np.clip(np.round(127.5+dy*127.5),0,255)
 orm[yy,xx,0]=np.round(255*sat(metal))
 orm[yy,xx,3]=np.round(255*sat(gloss))
 for layer in rgb:
  color=layer[yy,xx]
  # clear the older projected ink under the new service door
  X,Y,Z=np.moveaxis(P,-1,0)
  # Resolve the diagonal recognition bands at the actual UV sample, eliminating the zig-zag from vertex interpolation.
  span=abs(X)
  band=span+.217*Z
  cap=(band>5.056)&(Z>-1.925)
  if cap.any():
   section=band[cap]
   xp=span[cap];zp=Z[cap]
   base=np.array([96.,118.,132.] if layer is rgb[0] else [128.,133.,138.])
   boot=np.array([48.,69.,82.] if layer is rgb[0] else [86.,89.,92.])
   def fade(a,b,mask):return a+(np.asarray(b)-a)*mask[:,None]
   hue=fade(base,[53,73,86] if layer is rgb[0] else [91,95,98],sat((section-5.173)/.012))
   hue=fade(hue,[223,156,54],sat((.14-abs(section-5.414))/.009))
   hue=fade(hue,[216,223,217],sat((.047-abs(section-5.175))/.01))
   lead=np.interp(xp,[4.23,5.42,6.07,6.26],[.067,-.762,-1.327,-1.59])
   hue=fade(hue,boot,sat((zp-lead+.133)/.019))
   hue=fade(hue,[75,96,112] if layer is rgb[0] else [111,115,119],sat((-zp-1.903)/.016))
   color[cap]=hue
  bare=(abs(X)<.563)&(Z< -3.99)&(Z> -4.70)&(Y>.891)
  if layer is rgb[0]:color[bare]=[113,136,151]
  else:color[bare]=[143,149,154]
  alloy=np.array([69,79,89])-boundary[...,None]*np.array([17,20,20])
  color=color*(1-heat[...,None])+alloy*heat[...,None]
  layer[yy,xx]=np.clip(color*shade[...,None],0,255)
for key,img in zip(['BlueCoat','GreyCoat','Micro','Mask'],rgb+[normal,orm]):
 view=img[:4095,:4095].reshape(585,7,585,7,-1)
 view[:,0]=view[:,1];view[:,6]=view[:,5];view[:,:,:,0]=view[:,:,:,1];view[:,:,:,6]=view[:,:,:,5]
 Image.fromarray(img).save(key+'.png',compress_level=3)
 print(key,Path(key+'.png').stat().st_size,flush=True)

