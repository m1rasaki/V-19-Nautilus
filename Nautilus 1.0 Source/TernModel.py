"""Tern external surfaces and rig. Builds Tern.bin for Unity and Tern.glb for DCCs.
Units are metres. Right, up, nose are local X, Y, Z. Requires Pillow and numpy.
"""
from pathlib import Path
import struct, io, math
import numpy as np
from math import pi, sin, cos, radians as rad, sqrt
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from collections import defaultdict
rng=np.random.default_rng(1903)
W,H=3072,2048
BLUE='#4d607c';STEEL='#465675';INK='#1b222d';SEAL='#2a3340';PORC='#cdc8be';PEARL='#b6b7b9';EDGE='#e2dccc';FIRE='#ff6506'
# Surface drawings are made in texture space, completely independent of camera angle.
tex=Image.new('RGB',(W,H),BLUE)
draw=ImageDraw.Draw(tex)
occ=Image.new('L',tex.size);ao=ImageDraw.Draw(occ)
def path(pts,c=INK,w=2):
 draw.line(pts,fill=c,width=w,joint='curve')
def seam(pts,w=2):
 path([(x+1,y+2) for x,y in pts],'#c5c9cd',w)
 path(pts,INK,w)
 ao.line(pts,fill=138,width=5,joint='curve')
def pl(pts,c,outline=True):
 draw.polygon(pts,fill=c)
 if outline:seam(pts+[pts[0]])
def hatch(rect,rr=8,c=STEEL,w=2):
 x,y,r,b=rect
 draw.rounded_rectangle((x+1,y+2,r+1,b+2),rr,fill='#bcbcc0')
 draw.rounded_rectangle(rect,rr,fill=c,outline=INK,width=w)
 ao.rounded_rectangle(rect,rr,outline=165,width=4)
def riv(x,y,r=4):
 x,y=round(x),round(y)
 draw.ellipse((x-r,y-r,x+r,y+r),fill='#928a7c',outline='#272c33',width=max(1,r//3))
 path([(x-r*.62,y+.55*r),(x+.42*r,y+.55*r)],'#d8d3c3',1)
 path([(x-1,y+1),(x+1,y-1)],'#333743',2)
 ao.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),fill=130)
def latch(x,y,s=1):
 a,b=8*s,14*s
 hatch((x-a,y-b,x+a,y+b),2,'#77746e')
 path([(x-.7*a,y),(x+.7*a,y)],INK,3)
 riv(x,y-.6*b,2)
def label(text,x,y,width,height,angle=0,c='#edece9'):
 font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',220)
 tmp=Image.new('L',(880,400));ImageDraw.Draw(tmp).text((8,8),text,font=font,fill=255,stroke_width=1);tmp=tmp.filter(ImageFilter.MinFilter(7))
 tmp=tmp.crop(tmp.getbbox()).transpose(Image.Transpose.FLIP_LEFT_RIGHT).resize((width,height),Image.Resampling.LANCZOS).rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
 tex.paste(c,(int(x-tmp.width/2),int(y-tmp.height/2)),tmp)
def bird(x,y,width,angle=0):
 # Swept tern with forked tail, feathered trailing edge and pointed bill
 pts=[(-.52,-.27),(-.27,-.194),(-.114,-.124),(-.032,-.086),(.046,-.097),(.13,-.075),(.227,-.15),(.419,-.294),(.535,-.35),(.378,-.137),(.218,.067),(.119,.092),(.082,.14),(.033,.151),(-.047,.182),(-.205,.309),(-.094,.12),(-.068,.055),(-.237,-.048)]
 a=rad(angle)
 def project(xs):
  return [(x+width*(u*cos(a)-v*sin(a)),y+width*(u*sin(a)+v*cos(a))) for u,v in xs]
 pl(project(pts),'#eeedeb',False)
 pl(project([(.053,.12),(.24,.113),(.119,.08)]),'#eeedeb',False)
# wrap coordinate x=1024 at crown, increasing y towards the nose
for sign in [-1,1]:
 def uv(ls):return [(1024+sign*x,y) for x,y in ls]
 def shape(ls,c):pl(uv(ls),c)
 def track(ls,w=2):seam(uv(ls),w)
 def access(x,y,w,h,c=STEEL,r=9):
  x=1024+sign*x
  hatch((x-w/2,y-h/2,x+w/2,y+h/2),r,c)
 def screw(x,y,r=4):riv(1024+sign*x,y,r)
 # warm grey belly wraps up and over the cheeks
 boundary=[(365,0),(367,337),(310,422),(290,561),(372,683),(410,854),(420,964),(386,1061),(360,1213),(316,1346),(269,1466),(255,1596),(196,1698),(145,1714),(0,1718)]
 shape(boundary+[(0,1800),(1023,1800),(1023,0)],PORC)
 shape([(698,0),(733,600),(741,1080),(719,1340),(786,1484),(853,1492),(870,1612),(1023,1646),(1023,0)],'#bcb9b1')
 # faceted collar beneath fins, upper engine cheeks
 shape([(62,0),(64,131),(109,192),(187,229),(211,303),(330,374),(367,337),(365,0)],'#4e6079')
 shape([(96,495),(205,487),(254,426),(316,398),(367,337),(325,188),(552,180),(578,279),(468,530),(400,619),(286,709),(190,673)],'#c3c3c4')
 track([(0,210),(145,210),(200,266),(236,359),(254,426)])
 track([(363,239),(419,308),(439,424),(562,477),(694,480)])
 track([(389,570),(480,579),(509,671),(722,680)])
 track([(618,360),(587,518),(577,796),(469,927),(414,932)])
 # wing box border and dog-legged seams at side of cockpit pod
 track([(100,497),(111,610),(139,687),(206,727),(232,764),(261,911),(344,981),(419,976)])
 track([(315,1018),(344,1092),(384,1100)])
 track([(609,515),(616,731),(675,801),(677,1095),(735,1153)])
 track([(390,1059),(529,1068),(565,1092),(631,1092),(706,1078)])
 track([(360,1213),(397,1266),(490,1273),(511,1321),(602,1321),(646,1277),(731,1272)])
 track([(114,1348),(197,1348),(213,1368),(227,1446)])
 track([(268,1468),(341,1468),(394,1490),(488,1491),(506,1438),(564,1422),(622,1424),(709,1487)])
 track([(174,1695),(208,1727),(213,1799)])
 track([(93,1270),(123,1285),(148,1321),(156,1402),(196,1511),(190,1635),(168,1690)])
 access(457,1165,88,138,'#bcb7ae',15)
 for u in [-1,1]:
  for v in [-1,1]:screw(457+u*28,1165+v*58,3)
 access(530,1009,126,48,'#b9b5ad',5)
 access(585,782,85,141,'#b4b1ac',13)
 for i in range(6):
  access(585,737+i*17,55,9,'#343842',4)
 for x,y in [(130,241),(207,318),(217,347),(307,355),(249,437),(263,490),(140,604),(195,623),(159,657),(173,682),(232,806),(273,935),(312,976),(351,1010),(313,1084),(325,1172),(243,1422),(161,1317),(187,1381),(130,1622),(194,1614),(238,1547),(356,1162),(501,1141),(575,1110),(693,1105),(660,1012),(696,1377),(405,1238),(501,1476),(532,1381),(739,1190),(391,638),(446,606),(663,556)]:
  screw(x,y,4)
 for x,y in [(119,1516),(172,592),(307,905),(690,959),(580,1182)]:latch(1024+sign*x,y,.95)
 # shouldered insignia as in the perspective reference
 latch(1024+sign*246,1188,.85)
 label('03',1024+sign*242,965,57,56,sign*80,'#c2c4c8')
 # subcutaneous access panels and service stencils
 for x,y in [(96,459),(466,1100),(480,1012),(323,395),(697,779)]:
  for j in range(3):path(uv([(x,y+j*5),(x+[27,18,32][j],y+j*5)]),'#595954',2)
# continuous spine with pinched fore end, no centreline stripe
edge=[(0,26),(70,33),(91,188),(85,287),(95,498),(110,651),(133,829),(125,1113),(112,1223),(103,1249),(82,1265),(0,1266)]
pl([(1024+x,y) for x,y in edge]+[(1024-x,y) for x,y in edge[::-1]],'#52637c',True)

# seamless centreline where mirrored cheek panels meet

path([(1024,1315),(1024,1711)],BLUE,7)
path([(1024,1727),(1024,1798)],PORC,4)
hatch((957,267,1091,502),16,'#445572',3)
for x in (970,1078):
 for y in (287,472):riv(x,y,4)
latch(1024,450,.92)
hatch((966,1248,1082,1269),4,'#736f68')
for x in (981,1067):riv(x,1259)
draw.rectangle((958,102,1090,180),fill=PEARL,outline=SEAL,width=2)

# Arc-shaped flush access panel and quarter-turn retainers
for x in [946,1102]:
 for y in (689,1188):riv(x,y,4)
for y in range(331,413,14):
 hatch((995,y,1053,y+6),2,'#333c47',1)
for x in [982,1065]:
 for y in [563,569,575]:path([(x-8,y),(x+9,y)],'#7e8790',2)
bird(1024,859,219)
label('03',1024,1107,132,97)

# Wing texture, each side 950x400. Leading edge is at top.
for j in range(2):
 ox=2088;oy=24+j*492
 def p(q):return [(ox+x,oy+y) for x,y in q]
 def skin(q,c):pl(p(q),c)
 def split(q,w=2):seam(p(q),w)
 draw.rectangle((ox-14,oy-10,ox+960,oy+420),fill=PEARL)
 skin([(0,76),(60,73),(280,88),(329,85),(438,77),(530,78),(798,59),(945,42),(945,342),(805,332),(513,315),(413,313),(350,301),(263,302),(148,310),(35,288),(0,285)],BLUE if j==0 else '#969ca4')
 skin([(0,288),(86,297),(263,302),(350,301),(407,313),(806,332),(933,344),(933,413),(0,413)],PORC)
 split([(56,0),(57,66),(53,96),(44,109),(41,268),(55,285),(56,408)])
 split([(256,0),(263,64),(259,115),(265,266),(268,280),(294,296),(298,401)])
 split([(466,0),(468,90),(454,104),(451,284),(473,303),(478,402)])
 split([(618,0),(606,85),(614,96),(631,233),(618,289),(628,400)])
 split([(65,11),(257,11),(261,18)])
 split([(470,8),(685,12),(707,23)])
 skin([(60,260),(162,278),(163,416),(54,417),(54,272)],'#d4cec4')
 skin([(19,95),(41,104),(41,264),(4,258)],'#48566a')
 for x in [31,300,363]:
  skin([(x,12),(x+11,12),(x+11,106),(x+4,114),(x,131)],'#323c49')
  skin([(x,264),(x+14,269),(x+14,341),(x+2,348)],'#353f4b')
 for x in (80,400,500,810):
  riv(ox+x,oy+58,3);riv(ox+x,oy+284,3)
 for x,y,w,h in [(87,159,38,23),(211,238,35,24),(597,122,30,22),(858,208,29,29),(504,54,39,18)]:
  hatch((ox+x,oy+y,ox+x+w,oy+y+h),3,'#586575' if y>90 else '#a9aaae')
 for x in (63,139,248,281,411,484,610,671,817,874):
  for y in [129,259]:riv(ox+x,oy+y,3)
 for x in (82,241,520,611,824):riv(ox+x,oy+327,4)
 for x in [681,758]:
  pl(p([(x+4,-6),(x+50,-5),(x+40,413),(x-6,413)]),FIRE,False)
  path(p([(x+48,0),(x+41,405)]),'#c85512',2)
 skin([(886,0),(902,118),(907,279),(901,400),(948,400),(949,0)],'#4b5c75')
 split([(885,0),(901,118),(906,279),(900,400)],3)
# rudder skin
ox,oy=2090,1050
draw.rectangle((ox,oy,ox+450,oy+590),fill=BLUE)
skin([(0,0),(85,0),(87,385),(108,456),(42,578),(0,578)],'#bac0c7')
skin([(215,90),(437,90),(437,534),(309,522),(264,424),(234,360)],'#4d607a')
split([(0,118),(62,118),(129,146),(351,139),(436,153)])
split([(55,27),(89,43),(92,424),(113,481),(153,519),(363,517)])
skin([(0,490),(331,474),(427,439),(430,505),(0,560)],'#b3bbc5')
for x,y in [(116,169),(130,451),(189,458),(305,446),(161,68),(71,110),(243,111),(379,167),(416,419)]:riv(ox+x,oy+y,5)
# optical coating: layered blue reflection with bright green lower internal ghost
def noise(w,h,scale):
 return np.asarray(Image.fromarray(rng.integers(0,255,(max(2,h//scale),max(2,w//scale)),dtype=np.uint8)).resize((w,h),Image.Resampling.BICUBIC),dtype=np.float32)/255-.5
rgb=np.asarray(tex).astype(np.float32)
nm=noise(W,H,1)*16+noise(W,H,5)*8+noise(W,H,33)*5+noise(W,H,220)*8
cavity=np.asarray(occ.filter(ImageFilter.GaussianBlur(5))).astype(float)/255
nm-=cavity*115
# fine chips in the paint around metal edges
nm+=np.where((noise(W,H,3)>.28)&(cavity>.075),rng.uniform(8,52,(H,W)),0)
rgb+=nm[:,:,None]
tex=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
d=ImageDraw.Draw(tex)
for _ in range(2100):
 x,y=rng.integers([0,0],[W,H])
 if rng.random()<.45:
  d.line([(x,y),(x+int(rng.normal(0,1)),y+int(rng.normal(0,3)))],fill=tuple(int(v*.74) for v in tex.getpixel((x,y))),width=1)
def coating():
 y,x=np.mgrid[-1:1:432j,-1:1:432j]
 r=x*x+y*y
 horizon=.035+.125*x+.018*np.sin(13*x)+.009*np.sin(43*x)
 g=np.clip((horizon-y)*6,0,1)
 rgb=(g[:,:,None]*np.array([70,99,162])+(1-g[:,:,None])*np.array([15,28,54]))
 rgb+=np.exp(-((y+.16+x*.13)/.27)**2)[:,:,None]*[24,26,55]
 rgb+=np.exp(-((y-.47)/.34)**2)[:,:,None]*[7,57,74]
 rgb*=np.clip(1-r*.87,0,1)[:,:,None]
 for a,b,v,col in [(-.43,-.36,.23,[98,105,108]),(-.46,-.37,.077,[255,252,241]),(.36,.42,.33,[13,138,79]),(.35,.42,.105,[127,255,176]),(.34,.42,.045,[200,255,226]),(-.17,-.1,.09,[23,46,42])]:
  rgb+=np.exp(-((x-a)**2+(y-b)**2)/(v*v))[:,:,None]*col
 return Image.fromarray(np.clip(rgb,0,255).astype(np.uint8))
tex.paste(coating(),(2612,1089))
stream=io.BytesIO();tex.save(stream,format='PNG');texture=stream.getvalue()
# Indexed hard-surface mesh builder. Cavity, cladding and hinge parts use
# different materials so a grazing view shows rolled edges and panel depth.
palette=[]
def mat(name,hex,metal=.25,smooth=.42,atlas=False):
 palette.append((name,bytes.fromhex(hex),metal,smooth,atlas));return len(palette)-1
SKIN=mat('Marine enamel','ffffff',.23,.39,True)
LENS=mat('Optical coating','ffffff',.12,.85,True)
B=mat('Storm blue','52637d')
F=mat('Deep slate','414f64')
WHT=mat('Ivory ceramic','cfc9be',.16,.37)
X=mat('Seal','21242a',.21,.32)
K=mat('Graphite','11141a',.17,.31)
M=mat('Titanium','747981',.73,.53)
A=mat('Anodised aluminium','9ea6b2',.49,.51)
P=mat('Parkerized steel','3e4349',.62,.52)
C=mat('Satin nickel','b9b4aa',.63,.45)
Z=mat('Burnished steel','504b47',.58,.49)
E=mat('Marker','ed7820',.2,.53)
D=mat('Shadow','080a10',.09,.16)
T=mat('Ceramic white','e2dfd8',.2,.39)
mesh=defaultdict(list)
part=0
joints=[('Monocoque',-1,0,0,0),('Port root',0,-.156,.016,-.009),('Starboard root',0,.156,.016,-.009),('Port stabilizer',0,-.088,.014,-.187),('Starboard stabilizer',0,.088,.014,-.187),('Impeller',0,0,.023,-.323),('Rotary',0,-.094,-.048,.305),('Port tip',1,-.208,.086,.0),('Starboard tip',2,.208,.086,0)]
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
def grid(positions,material,uv=None,reverse=False,wrap=False,out=None):
 p=np.asarray(positions,dtype=float)
 u=np.gradient(p,axis=0)
 v=(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1)) if wrap else np.gradient(p,axis=1)
 n=norm(np.cross(u,v))
 a,b=p.shape[:2]
 if out is not None:reverse=np.sum(n[a//2,b//2]*out)<0
 if reverse:n=-n
 if uv is None:uv=np.zeros((a,b,2))
 else:uv=np.array(uv)/[W,H];uv[:,:,1]=1-uv[:,:,1]
 ix=np.arange(a*b).reshape(a,b)
 if wrap:ix=np.c_[ix,ix[:,0]]
 q,r,s,t=ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]
 tris=np.stack((q,r,s,q,s,t),axis=-1).reshape(-1,3)
 if reverse:tris=tris[:,::-1]
 mesh[part,material].append((np.concatenate((p,n,uv),axis=2).reshape(-1,8),tris.ravel()))
def ring(o,axis,profile,material,N=24):
 # lathed from a radius/axial position profile, ordered aft to fore
 w=norm(np.array(axis,float))
 u=norm(np.cross(w,[0,1,0] if abs(w[1])<.9 else [1,0,0]));v=np.cross(w,u)
 a=np.arange(N)*2*pi/N
 basis=np.outer(np.cos(a),u)+np.outer(np.sin(a),v)
 grid([np.array(o)+w*h+max(.00001,r)*basis for r,h in profile],material,reverse=True,wrap=True)
def disk(o,axis,r,h,c,N=20,inner=0,bevel=0):
 b=min(bevel,(r-inner)*.45,h*.42)
 l=h/2
 if b>0:
  ring(o,axis,[(inner,-l),(r-b,-l),(r-.28*b,-l+b*.28),(r,-l+b),(r,l-b),(r-.28*b,l-b*.28),(r-b,l),(inner,l)],c,N)
 else:
  for f in [[(inner,-l),(r,-l)],[(r,-l),(r,l)],[(r,l),(inner,l)]]:ring(o,axis,f,c,N)
 if inner:ring(o,axis,[(inner,l),(inner,-l)],c,N)
def ball(o,r,c,n=24):
 a=np.arange(n)*2*pi/n
 grid([o+np.c_[np.cos(a)*cos(b),np.sin(a)*cos(b),np.full(n,sin(b))]*r for b in np.linspace(-1.566,1.566,n//2+1)],c,reverse=True,wrap=True)
def block(o,size,c,b=.0015,rot=0):
 # Rounded cuboid. Six quad grids sharing normals along the bevels.
 a=np.array(size)*.5;b=min(b,*a*.8)
 m=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
 for axis in range(3):
  for side in [-1,1]:
   p=np.zeros((4,4,3));p[:,:,axis]=side*a[axis]
   for i in range(2):
    k=(axis+i+1)%3;v=a[k]
    p[:,:,k]=np.array([-v,-v+b,v-b,v]).reshape((1,4) if i else (4,1))
   q=np.clip(p,b-a,a-b);dirs=norm(p-q)
   grid((q+b*dirs)@m.T+o,c,reverse=side==-1)
   mesh[part,c][-1][0][:,3:6]=(dirs@m.T).reshape(-1,3)
def axisN(points,k):
 points=np.asarray(points)
 return np.interp(k,points[:,0],points[:,1])
def spline(xs,ys,x):
 xs=np.array(xs);ys=np.array(ys)
 i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2)
 m=np.gradient(ys,xs)
 a=xs[i];b=xs[i+1];s=(x-a)/(b-a)
 return (2*s**3-3*s*s+1)*ys[i]+(-2*s**3+3*s*s)*ys[i+1]+(s**3-2*s*s+s)*(b-a)*m[i]+(s**3-s*s)*(b-a)*m[i+1]
def sample(points,values):
 return np.array([spline(np.array(points).T[0],v,values) for v in np.array(points).T[1:]])
# Fuselage. Wide cheeks transition into a narrow fan pedestal. The prow
# has an overhanging eyebrow, a cutaway sensor throat and a recessed gun port.
hull=[(-.318,.046,.062,-.029),(-.269,.067,.078,-.051),(-.209,.093,.087,-.063),(-.135,.12,.102,-.076),(-.06,.128,.112,-.083),(.031,.142,.12,-.088),(.121,.143,.115,-.094),(.198,.138,.103,-.098),(.262,.129,.086,-.094),(.299,.119,.066,-.085),(.335,.103,.043,-.062),(.355,.091,.03,-.044),(.368,.077,.013,-.022)]
def smooth(a,b,x):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)
def envelope(t,a,offs=0):
 w,top,base=sample(hull,t)
 c=np.cos(a);s=np.sin(a)
 squareness=2.28+.46*smooth(-.24,.12,t)
 k=(abs(c)**squareness+abs(s)**squareness)**(-1/squareness)
 x=(w+offs)*s*k
 y=(top+base)/2+((top-base)/2+offs)*c*k
 z=t-.051*smooth(.29,.366,t)*smooth(.007,-.039,y)
 # sunk gallery surrounding the rotor with raised perimeter on the port side
 notch=smooth(-.052,-.086,x)*smooth(-.005,-.025,y)*smooth(-.088,-.064,y)*smooth(.18,.24,t)
 z-=.016*notch;x+=.030*notch
 return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def hullUV(t,a):return np.stack(np.broadcast_arrays(1024+np.asarray(a)*313,60+(np.asarray(t)+.318)*2470),axis=-1)
def skinGrid(t,a,c=SKIN,offs=0):
 grid(envelope(t,a,offs),c,hullUV(t,a))
ts=np.linspace(-.318,.368,105)
aa=np.linspace(-pi,pi,131)
t,a=np.meshgrid(ts,aa,indexing='ij')
skinGrid(t,a)
# Close aft and front. Wrap a light-coloured lip around the dark optical seat.
for z,rim in [(-.318,K),(.368,WHT)]:
 p=envelope(z,aa)
 mid=np.mean(p,axis=0)
 grid([p,mid+(p-mid)*.89,mid+(p-mid)*.001],rim,out=[0,0,z])
# Floating centre spine, radiused cover over the forward maintenance bay
def raised(coords,amount):
 z=np.linspace(coords[0][0],coords[-1][0],38)
 ar=sample(coords,z)[0]
 u=np.array([-1,-.983,-.944,*np.linspace(-.89,.89,12),.944,.983,1])
 a=np.outer(ar,u)
 t=np.broadcast_to(z[:,None],a.shape)
 dh=np.minimum(smooth(1,.936,abs(u)),np.minimum(smooth(z[0],z[0]+.004,t),smooth(z[-1],z[-1]-.005,t)))*amount
 skinGrid(t,a,SKIN,dh+.00015)
raised([(-.242,.245),(-.16,.304),(-.094,.32),(.02,.411),(.115,.393),(.157,.33),(.169,.228)],.0021)
# Gimbal cavity: spherical trunnion, captive pivot cheeks and two coated objectives.
ball([0,-.035,.335],[.079,.054,.041],D)
ball([0,-.034,.329],[.057,.055,.057],X,36)
for d in [-1,1]:
 ball([.049*d,-.029,.339],[.020,.046,.043],X)
 disk([.066*d,-.033,.338],[d,0,0],.021,.007,X,26,bevel=.002)
 disk([.068*d,-.033,.338],[d,0,0],.013,.001,P,22)
for x,y,z,r in [(0,-.022,.382,.030),(0,-.061,.376,.014)]:
 for i,(radius,m) in enumerate([(1.13,K),(1.076,M),(1.048,X),(1.012,P)]):
  disk([x,y,z+i*.00085],[0,0,1],r*radius,.004,m,44,inner=r*(radius-.07),bevel=.0004)
 ur,ang=np.meshgrid(np.linspace(.001,1,13),np.linspace(0,2*pi,56),indexing='ij')
 xx=ur*np.cos(ang);yy=ur*np.sin(ang)
 grid(np.stack([x+r*xx,y+r*yy,z+.003+r*.31*(1-ur**2)],axis=-1),LENS,np.stack([2828-210*xx,1305-210*yy],axis=-1))
# Six rolled sleeves, bored faceplate and a second support band.
ball([-.087,-.048,.233],[.028,.024,.062],K)
# Recess under the cheek with metal guide rails.
for y in [-.064,-.032]:
 disk([-.093,y,.261],[0,0,1],.0035,.065,Z,10)
disk([-.096,-.048,.265],[0,0,1],.019,.008,M,24,bevel=.0016)
disk([-.096,-.048,.268],[0,0,1],.017,.005,K,24,bevel=.001)
for zz,r,l,c in [(.232,.021,.054,P),(.245,.020,.009,K),(.270,.0178,.009,M)]:
 disk([-.096,-.048,zz],[0,0,1],r,l,c,26,bevel=.001)
part=6
for z,r,h,c in [(-.015,.018,.007,M),(.002,.0185,.008,P),(.006,.018,.001,M)]:
 disk([0,0,z],[0,0,1],r,h,c,32,bevel=.00045)
for i in range(7):
 a=(i-1)*pi/3
 x,y=(.0116*cos(a),.0116*sin(a)) if i else (0.,0.)
 disk([x,y,-.014],[0,0,1],.0046,.044,M,14,bevel=.0004)
 disk([x,y,.0083],[0,0,1],.0037,.0007,D,14)
part=0
# A visible forward-facing fan lip and centre fairing.
o=(0,.023,-.327)
ring(o,[0,0,1],[(.076,-.04),(.087,-.037),(.092,-.031),(.095,-.017),(.095,.007),(.092,.021),(.089,.026),(.086,.027)],F,64)
ring(o,[0,0,1],[(.086,.027),(.083,.0265),(.081,.023),(.079,.017),(.078,-.015),(.075,-.04)],K,64)
ring(o,[0,0,1],[(.091,.023),(.09,.026),(.086,.0275),(.084,.027)],M,64)
disk((0,.023,-.367),[0,0,1],.077,.01,D,48)
disk((0,.023,-.294),[0,0,1],.043,.051,P,40,bevel=.004)
disk((0,.023,-.279),[0,0,1],.04,.029,F,36,bevel=.006)
part=5
for i in range(12):
 u,v=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,6),indexing='ij')
 a=i*pi/6+.17*u+.209*v
 r=.034+u*.045
 grid(np.stack([np.sin(a)*r,np.cos(a)*r,-.012*v*(1-.5*u)+.005*(1-v*v)-.004*u],axis=-1),M if i%2 else Z,out=[0,0,1])
# Double spar and moving root locks.
part=0
for d in [-1,1]:
 block([.134*d,.017,-.009],[.039,.049,.202],X,.005)
 for z in [-.074,-.009,.057]:
  block([.143*d,.017,z],[.022,.057,.044],P,.003)
  disk([.153*d,.017,z],[0,0,1],.013,.047,K,16)
  disk([.14*d,.046,z],[0,1,0],.004,.002,M,10)
  block([.147*d,.016,z+.022],[.042,.03,.01],K,.002)
  disk([.158*d,.014,z+.028],[0,0,1],.011,.014,P,16)
 for z in [-.047,.018]:
  disk([.152*d,.021,z],[0,0,1],.009,.038,M,14)
  block([.149*d,.029,z],[.014,.012,.036],Z)
 ball([.087*d,.002,-.191],[.024,.033,.10],F)
# Each wing has an inner and outer airfoil, a machined knuckle, stepped skins
# and a separate, lighter leading edge. Span and chord in the flight pose.
outline=[(0,.111,-.105,0,.022),(.055,.097,-.11,.021,.024),(.135,.083,-.108,.058,.022),(.208,.07,-.108,.086,.020),(.264,.073,-.113,.076,.022),(.382,.084,-.11,.051,.018),(.466,.088,-.094,.028,.017),(.51,.089,-.082,.015,.014),(.535,.088,-.07,.007,.013),(.551,.086,-.052,.004,.012),(.56,.083,-.032,.002,.011),(.566,.074,.002,0,.009),(.568,.048,.033,-.002,.005)]
# Move the tip-to-knee joint origin into the right local basis.
for d in [-1,1]:
 for outer in [False,True]:
  part=(7 if outer else 1)+(d>0)
  pivot=np.array([d*.208,.086,0]) if outer else np.zeros(3)
  start,end=(.221,.566) if outer else (.005,.195)
  def wing(u,q,sg,shrink=0):
   le,te,level,t=sample(outline,u)
   z=le+(te-le)*q
   profile=(np.maximum(0,np.sin(pi*q))**.62)*(1.27-.62*q)
   h=level+.004*profile+sg*(.004+t*profile-shrink)
   return np.stack(np.broadcast_arrays(d*u,h,z),axis=-1)-pivot
  def winguv(u,q,sg):
   return np.stack(np.broadcast_arrays(2088+u*1648,24+(0 if sg>0 else 492)+q*400),axis=-1)
  def section(a,b,div):
   return np.unique(np.r_[np.linspace(a,b,div),a+.0007,a+.002,b-.002,b-.0007])
  for sg in [1,-1]:
   breaks=[start,.294,.538,end] if outer else [start,.034,.161,end]
   for left,right in zip(breaks,breaks[1:]):
    count=15 if right==end and outer else max(5,int((right-left)*75))
    us=section(left,right,count)
    for lo,hi in [(0,.22),(.22,.783),(.783,1)]:
     qs=np.r_[lo,lo+.004,lo+.012,np.linspace(lo+.024,hi-.024,10),hi-.012,hi-.004,hi]
     u,q=np.meshgrid(us,qs,indexing='ij')
     gap=np.minimum(np.minimum(u-left,right-u),.181*np.minimum(q-lo,hi-q))
     shrink=.00245*smooth(.0029,0,gap)
     grid(wing(u,q,sg,shrink),SKIN,winguv(u,q,sg),reverse=d*sg<0)
   for edge in (start,end):
    q=np.linspace(0,1,26);u=np.zeros_like(q)+edge
    grid([wing(u,q,1,.002),wing(u,q,-1,.002)],P if edge<.55 else F,out=[d*(-1 if edge==start else 1),0,0])
  for edge in [0,1]:
   u=np.linspace(start,end,64);q=np.zeros_like(u)+edge
   grid([wing(u,q,1,.0024),wing(u,q,-1,.0024)],C,out=[0,0,1 if edge==0 else -1])
  if not outer:
   # Flush fairing over the spar root.
   disk([.001*d,.003,.001],[0,0,1],.018,.179,P,16,bevel=.003)
   for z in [.032,.061]:
    disk([0,.003,z],[0,0,1],.019,.016,M,16,bevel=.0015)
   # Deliberate breaks in the armour where the hinge barrels emerge.
   disk([0,.003,.001],[0,0,1],.013,.194,K,20)
   for k in [-.076,-.021,.043,.088]:
    block([d*.011,.003,k],[.027,.03,.032],P,.003)
    disk([d*.011,.02,k],[0,1,0],.0039,.002,A,12)
   for z in [-.097,.101]:
    disk([0,.003,z],[0,0,1],.009,.006,M,18,bevel=.001)
   hub=[.208*d,.082,-.017]
   disk(hub,[0,0,1],.017,.148,K,20)
   for k in [-.079,-.041,-.004,.035]:
    block([.208*d,.085,k],[.032,.033,.032],P,.0025)
    disk([.208*d,.102,k],[0,1,0],.004,.002,M,12)
   for z0 in [-.059,.017]:
    block([.208*d,.084,z0],[.042,.027,.015],Z,.003)
   for z0 in [-.071,-.022,.026]:
    block([.208*d,.069,z0],[.051,.008,.039],A,.003)
   block([.208*d,.077,.053],[.029,.014,.033],Z,.004)
   disk([.208*d,.087,.057],[0,1,0],.0045,.003,K,16)
   for xx in [.195,.222]:
    disk([xx*d,.079,.043],[0,0,1],.008,.033,M,14)
   disk([.208*d,.082,.062],[0,0,1],.0085,.005,Z,20,bevel=.001)
   disk([.208*d,.082,.065],[0,0,1],.006,.001,K,14)
 # swept, canted fins with layered rudders and bevelled tip caps
 part=3+(d>0)
 def rudder(t,q,sg):
  w=.167-.083*t
  x=sg*(.0015+(.011-.005*t)*np.sin(pi*q)**.57)+d*(q-.48)*.024*t
  y=.204*t+.013*q
  z=.063-.088*t-q*w-.043*smooth(.04,.21,t)
  return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
 for s in [-1,1]:
  u,v=np.meshgrid(np.linspace(0,1,18),np.linspace(0,1,19),indexing='ij')
  grid(rudder(u,v,s),SKIN,np.stack([2090+v*432,1050+u*552],axis=-1),reverse=s>0)
 for edge in (0,1):
  a=np.linspace(0,1,20)
  grid([rudder(a,edge+0*a,1),rudder(a,edge+0*a,-1)],A,out=[0,0,1-2*edge])
 grid([rudder(1+0*a,a,1),rudder(1+0*a,a,-1)],F,out=[0,1,0])
 disk([0,.008,-.011],[1,0,0],.014,.033,P,16,bevel=.002)
# Same rotation and hinge translations as Unity. Flatten gull angles
# before swinging the feathered wing panels aft.
def pose(j,t):
 d=1 if j%2==0 else -1
 v=np.array(joints[j][2:],float)
 rot=np.zeros(3)
 if j in [1,2]:
  v+=np.array([.015*d,.006,.246])*t
  rot=np.array([73*t,90*t*d,-d*22.46*t])
 elif j in [7,8]:rot[2]=d*29*t
 elif j in [3,4]:
  v[0]+=.014*d*t
  rot=np.array([-55*t,0,-d*(28-23*t)])
 return v,rot
def transformed(p,j,t):
 while j>=0:
  shift,(x,y,z)=pose(j,t)
  for k,l,degrees in [(0,1,z),(1,2,x),(2,0,y)]:
   a=rad(degrees)
   if a:p[:,[k,l]]=p[:,[k,l]]@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
  p+=shift;j=joints[j][1]
 return p
groups=[]
for (joint,c),chunks in sorted(mesh.items()):
 v=[];idx=[];size=0
 for pts,tris in chunks:
  v.append(pts);idx.append(tris+size);size+=len(pts)
 v=np.vstack(v);idx=np.concatenate(idx)
 assert np.isfinite(v).all() and len(v)<65535
 groups.append((joint,c,v,idx))
print('Mesh',len(groups),'draw groups',sum(len(idx)//3 for _,_,_,idx in groups),'triangles')
for f in [0,1]:
 vertices=np.vstack([transformed(v[:,:3].copy(),j,f) for j,c,v,idx in groups])
 lo=vertices.min(axis=0);hi=vertices.max(axis=0)
 print(['open','folded'][f],lo.round(5),hi.round(5),(hi-lo).round(5))
 if f:
  for j,c,v,idx in groups:
   vs=transformed(v[:,:3].copy(),j,f)
   if np.any(vs<[-.225,-.115,-.764]) or np.any(vs>[.225,.133,.764]):print('outside',j,c,vs.min(0),vs.max(0))
  x,y,z=vertices.T
  assert not np.any((abs(abs(x)-.2)<.011)&(y<-.085)), 'folded rail interference'
  assert not np.any((abs(abs(z)-.375)<.038)&(abs(x)<.139)&(y<-.09)), 'folded saddle interference'
  assert np.all(lo>[-.225,-.115,-.764]) and np.all(hi<[.225,.133,.764])
with Path('Tern.bin').open('wb') as out:
 out.write(struct.pack('<ii',len(groups),len(texture)));out.write(texture)
 for j,c,v,idx in groups:
  name,rgb,metal,gloss,uv=palette[c]
  out.write(struct.pack('<i3Bff?ii',j,*rgb,metal,gloss,uv,len(v),len(idx)))
  out.write(v.astype('<f4').tobytes());out.write(idx.astype('<i4').tobytes())


