import numpy as np
import math
from pathlib import Path
def hexrgb(c):return np.array([int(c[j:j+2],16)/255 for j in [0,2,4]],np.float32)**2.2
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def mix(a,b,w):return a+(b-a)*w[:,None]
def coating(v,faces):
 X,y,z=v.T;x=abs(X)
 # Broad bands of naval paint. All masks evaluated in original hull space.
 col=mix(hexrgb('506778'),hexrgb('718897'),smooth((y-.02)*.99))
 col=mix(col,hexrgb('607684'),smooth((x-2.95)/.23)*smooth((z+3.53)*2))
 water=-.32+.012*(z+.25)**2+.026*np.maximum(z-3,0)+.02*np.maximum(-z-2,0)
 col=mix(col,hexrgb('243a49'),smooth((water+.11-y)/.048))
 col=mix(col,hexrgb('182b39'),smooth((water-.264-y)/.112))
 sheer=y-water-.031
 # side bow wave, underside rub strips
 col=mix(col,hexrgb('3a4e58'),smooth((.072-x)/.042)*smooth((-y-.224)/.21))
 col=mix(col,hexrgb('455d68'),smooth((.087-abs(x-1.562))/.063)*smooth((-y-.808)/.14))
 col=mix(col,hexrgb('253a47'),smooth((z-6.096+.158*(y-.14))/.064))
 # radome and anti-glare band forward of the cockpit
 col=mix(col,hexrgb('2b404c'),smooth((.708-x-.28*(z-4.64))/.057)*smooth((y-.433)/.116)*smooth((z-4.251)/.18))
 # swept outer wing panels
 wing=smooth((z+3.483)/.3)*smooth((x-2.8)/.24)
 band=x+.217*z
 col=mix(col,hexrgb('354956'),smooth((band-5.154)/.046)*wing)
 col=mix(col,hexrgb('df9c36'),smooth((.157-abs(band-5.414))/.046)*wing)
 col=mix(col,hexrgb('d8dfd9'),smooth((.059-abs(band-5.175))/.032)*wing)
 # Boots follow the leading edge, recessed trailing-edge surfaces.
 lead=np.interp(x,[2.66,3.04,4.23,5.42,6.07,6.26],[1.166,.864,.067,-.762,-1.327,-1.59])
 col=mix(col,hexrgb('304552'),smooth((z-lead+.157)/.068)*wing)
 col=mix(col,hexrgb('4b6070'),smooth((-z-1.889)/.045)*wing)
 # Two-tone fins with diagonal tip caps
 fin=smooth((y-1.275)/.25)*smooth((-z-3.85)/.55)*smooth((2.39-x)/.21)
 col=mix(col,hexrgb('30485b'),fin)
 deck=y+.213*(z+5.777)
 col=mix(col,hexrgb('748998'),smooth((deck-2.254)/.068)*fin)
 col=mix(col,hexrgb('d8e0da'),smooth((deck-2.499)/.042)*fin)
 col=mix(col,hexrgb('df9a33'),smooth((deck-2.595)/.047)*fin)
 # Thermal sleeves ahead of the exhaust bearings and subtle hull cap.
 pod=smooth((x-1.64)/.15)*smooth((3.056-x)/.13)*smooth((y+.235)/.102)*smooth((z+3.744)/.28)
 col=mix(col,hexrgb('344b5d'),pod*smooth((-2.03-z)/.087))
 col=mix(col,hexrgb('283b48'),pod*smooth((-2.55-z)/.051))
 col=mix(col,hexrgb('b4c1c1'),pod*smooth((.043-abs(z+2.37))/.041))
 col=mix(col,hexrgb('434e56'),smooth((.65-x)/.14)*smooth((-z-4.978)/.082))
 # Rounded intake scarf, graphite throat inside.
 radius=(abs((x-1.91)/.527)**2.32+abs((y-.573)/.485)**2.32)**(1/2.32)
 mouth=2.276-.188*(x-1.91)+.158*(y-.574)
 lip=smooth((z-mouth+.151)/.095)*smooth((mouth+.136-z)/.15)*smooth((1.432-radius)/.168)
 col=mix(col,hexrgb('a8b5b9'),lip)
 lining=smooth((1.062-radius)/.079)*smooth((z-1.459)/.105)*smooth((mouth-.013-z)/.065)
 col=mix(col,hexrgb('253747'),lining)
 # Sheer strake just below the intakes

 cockpit=(((x/.56)**4+abs((z-2.95)/1.98)**4)**.25-1)*.56
 col=mix(col,hexrgb('202931'),smooth((.067-cockpit)/.053)*smooth((y-.115)/.061))
 col=mix(col,hexrgb('303e48'),smooth((.585-x)/.029)*smooth((.871-abs(z+2.895))/.039)*smooth((y-1.225)/.05)*smooth((1.39-y)/.067))
 # Vertex paint under thin registered ink layers. Full-resolution side text is projected
 # independently left and right so no lettering is mirrored.
 cen=v[faces].mean(1);xx,yy,zz=cen.T;ab=np.abs(xx)
 norm=np.cross(v[faces[:,1]]-v[faces[:,0]],v[faces[:,3]]-v[faces[:,0]])
 side=((zz>2.637)&(yy>-.167)&(yy<.904)&(ab>.31))|((zz< -4.111)&(yy>1.466)&(ab<2.435)&(xx*norm[:,0]<0))|((ab>1.754)&(yy<-.341)&(yy>-.958)&(zz<2.2)&(zz>-2.33))
 top=(norm[:,1]<0)
 p=v[faces];u=(p[:,:,0]+7)/28+np.where(top[:,None],0,.5)
 t=1-(7-p[:,:,2])/28
 u[side]=(7+p[side,:,2]*np.sign(xx[side,None]))/14
 t[side]=1-(np.where(xx[side,None]>0,2048,3072)+(3.06-p[side,:,1])*1024/4.72)/4096
 blank=((zz< -4.111)&(yy>1.466)&(ab<2.435)&~side)|((zz< -1.61)&(zz> -3.01)&(ab>2.715)&(ab<3.025)&(np.abs(yy-.43)>.175))
 blank |= (cockpit[faces].mean(1)<.053)&(yy>.145)
 blank |= (yy>1.29)&(ab<.9)&(zz<.23)&(zz> -4.06)
 u[blank]=.001;t[blank]=.999
 return sheer,col.astype('f'),np.stack([u,t],axis=-1).astype('f')

