"""Purpose-placed paint and shallow joint impressions, mapped onto the skin."""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import math
from math import cos,sin,pi
R=Path(__file__).parent
W=4096
ink=Image.new('RGBA',(W,W));height=Image.new('L',(W,W),128)
d=ImageDraw.Draw(ink);h=ImageDraw.Draw(height)
white='#e0e5dfef';dim='#d4e0e2b5';amb='#edac42fa';dark='#182c39c5';rubber='#14232cee'
def P(a,b):
 if side:return (round((a*side+7)*W/14),offset+round((3.06-b)*1024/4.72))
 return (offset+round((a+7)*2048/14),round((7-b)*2048/14))
def line(nodes,width=1,col=dark,bend=70):
 pts=[P(*x) for x in nodes]
 # Subpixel antialiasing for each polyline on its own local UV chart
 x0=min(x for x,y in pts)-5;y0=min(y for x,y in pts)-5
 w=max(x for x,y in pts)+6-x0;l=max(y for x,y in pts)+6-y0
 im=Image.new('RGBA',(w*4,l*4))
 ImageDraw.Draw(im).line([((x-x0)*4+2,(y-y0)*4+2) for x,y in pts],col,round(width*4),joint='curve')
 ink.alpha_composite(im.resize((w,l),Image.Resampling.LANCZOS),(x0,y0))
 if bend is not None:h.line(pts,bend,width,joint='curve')
def poly(nodes,col):d.polygon([P(*x) for x in nodes],col)
def oval(a,b,r,c,stroke=1,f=None):
 x,y=P(a,b);rr=max(1,round(r*(292 if side else 146)))
 d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=c,width=stroke,fill=f)
def label(a,b,t,size,col=white,angle=0):
 font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
 u,v=P(a,b)
 if angle:
  st=Image.new('RGBA',(size*len(t)+24,size*3))
  ImageDraw.Draw(st).text((st.width//2,st.height//2),t,font=font,fill=col,anchor='mm')
  st=st.rotate(angle,Image.Resampling.BICUBIC,expand=True);ink.alpha_composite(st,(u-st.width//2,v-st.height//2))
 else:d.text((u,v),t,font=font,fill=col,anchor='mm')
def lid(a,b,w,l,style=0):
 x,y=P(a-w/2,b+l/2);X,Y=P(a+w/2,b-l/2)
 x,X=sorted((x,X));rect=(x,y,X,Y);r=min(8,max(3,(Y-y)//6))
 d.rounded_rectangle(rect,r,fill=['#c2d4d814','#111f341f','#637e8f36'][style],outline='#192c3ca8',width=1)
 h.rounded_rectangle(rect,r,outline=53,width=1)
 for u in (x+4,X-4):
  for v in (y+4,Y-4):
   d.ellipse((u-1,v-1,u+1,v+1),fill='#1024319d');d.point((u,v+1),'#becaccc5')
 if X-x>45:
  d.rounded_rectangle((x+7,(y+Y)//2-2,x+14,(y+Y)//2+2),1,fill=rubber)
  d.line((x+8,(y+Y)//2+2,x+14,(y+Y)//2+2),dim)
def stencil(a,b):
 x,y=P(a,b)
 for i,w in enumerate((14,24,18,21)):
  d.line((x,y+i*3,x+w,y+i*3),dim)
def emblem(a,b,r):
 oval(a,b,r,white,3)
 poly([(a+r*x,b+r*y) for x,y in [(-1.46,.21),(-.4,.08),(0,.43),(.4,.08),(1.46,.21),(1.15,-.025),(.34,-.19),(0,-.63),(-.34,-.19),(-1.15,-.025)]],white)
 poly([(a+r*x,b+r*y) for x,y in [(-.29,.04),(0,.25),(.29,.04),(0,-.18)]],amb)
side=0
for offset in [0,2048]:
 for s in [-1,1]:
  def path(pts,*args):line([(s*a,b) for a,b in pts],*args)
  for a in [3.06,4.23,5.89]:path([(a,-1.916),(a,-2.49)],1,dark,30)
  path([(2.93,.74),(3.31,.5),(4.15,-.05),(5.34,-.89),(5.71,-1.24),(5.71,-1.91)],1)
  path([(3.11,.9),(3.17,.645),(3.13,.38),(3.13,-.965),(3.36,-1.2),(3.36,-1.92)])
  path([(3.36,-1.2),(5.71,-1.61)],1,'#22334074')
  path([(5.13,-.47),(5.14,-1.54)])

  path([(2.10,-6.305),(2.10,-5.98)],1,dark,35)
  path([(2.1,-5.04),(2.52,-5.32),(2.57,-5.92)])
  if not offset:
   if s>0:emblem(4.23,-.856,.355)
   else:label(-4.19,-.869,'019',57,white,0)
   for x,z in [(3.46,.093),(3.68,-.081),(4.91,-1.29)]:
    oval(s*x,z,.072,dark,1,'#73879038');oval(s*x,z,.045,'#14253583')
   lid(s*3.365,-.608,.289,.399);stencil(s*3.35,-.86)
   label(s*3.82,-1.688,'NO  STEP',8,dim)
   label(s*5.294,-1.788,'NO  STEP',7,dim)
   # Engine service zones deliberately sparse
   path([(1.218,1.72),(1.256,.51),(1.33,.26),(1.45,-1.22),(1.79,-2.31)])
   path([(1.25,.427),(2.513,.156),(2.674,-.087),(2.92,-.272)])
   path([(1.489,-1.52),(2.56,-1.52),(2.724,-1.37)])
   path([(1.74,-2.16),(2.79,-2.13)])
   lid(s*1.91,1.085,.513,.386)
   lid(s*2.251,-.805,.409,.672,1)
   stencil(s*2.224,-.606)
   for j in range(7):
    z=-.81-j*.038;path([(2.135,z),(2.338,z+.015)],3,rubber,36)
   oval(1.792*s,-.566,.137,dark,2,'#263f5030');oval(1.792*s,-.566,.084,dark,1)
   path([(.502,-4.74),(.602,-4.05),(.57,-3.38),(.429,-2.991),(.437,-.432),(.55,.19)])
   path([(.46,-2.34),(.794,-2.27),(1.14,-2.48),(1.53,-2.447)])
   lid(s*.884,-1.53,.417,.547,2)
   path([(.702,2.829),(.884,2.607),(1.11,2.485)])
   path([(.049,5.602),(.52,5.46),(.78,5.258)])
  else:
   lid(s*1.288,-1.462,.474,1.45,1)
   path([(1.29,-2.14),(1.29,-.78)],2,rubber,46)
   for z in [-1.937,-1.09]:lid(s*1.134,z,.073,.222)
   path([(1.666,-2.069),(1.734,-1.184),(1.736,.989),(1.532,2.454)])
   path([(.777,-2.873),(.893,-.912),(.87,.84),(.676,2.792),(.603,3.517)])
   lid(s*1.46,.464,.43,.62,2);lid(s*1.395,1.247,.396,.402)
   for z in [-2.56,-1.63,-.49,.82,2.25,3.185,4.591]:
    path([(0,z),(.513,z-.11),(.896,z-.11)],1,'#1524317f')
   for x in [3.16,4.58]:lid(x*s,-1.01,.147,.594,1)
   lid(3.655*s,-.491,.349,.528)
   pass
 if not offset:
  for z in [-4.28,-3.22,-1.175,-.142]:line([(-.476,z),(0,z+.057),(.476,z)])
  lid(0,-2.483,.479,.91);lid(0,-1.699,.467,.428,1)
  for j in range(5):line([(-.119,-1.629-.041*j),(.119,-1.629-.041*j)],3,rubber,32)
 else:
  lid(0,3.52,.435,1.43,1);line([(0,2.81),(0,4.231)],2,rubber,38)
  for z in (4.71,1.78,-2.106):oval(0,z,.15,dim,1,'#26313c99')
for side,offset in [(1,2048),(-1,3072)]:
 # z to page right for the starboard view. Both sides receive readable lettering.
 label(4.532,.381,'V-19',76,white)
 label(4.534,.145,'N A U T I L U S',22,dim)
 line([(4.089,.233),(4.963,.233)],2,amb,None)
 line([(5.53,.728),(5.435,.479),(5.409,.055),(5.576,-.336)],2)
 line([(3.745,.893),(3.732,.533),(3.822,.286),(3.822,-.129)],2)
 lid(3.326,.323,.383,.198)
 label(3.25,.585,'RESCUE',19,amb)
 line([(3.088,.527),(3.458,.527)],5,amb,None)
 poly([(3.454,.574),(3.534,.527),(3.454,.48)],amb)
 lid(2.879,.048,.238,.183,1)
 stencil(5.084,.24)
 line([(6.19,.63),(6.117,.262),(6.105,.044),(6.267,-.243)],2)
 # hinge line and identifier on each outer rudder
 line([(-5.94,1.56),(-5.94,2.754)],1,dark,22)
 label(-5.308,1.956,'019',107,white)
 label(-5.305,1.692,'M A R I T I M E',19,dim)
 for z in [-5.658,-5.501,-5.344]:line([(z,2.24),(z+.102,2.326)],7,white,None)
 # marine access and mooring marks on float cheeks

 oval(-.532,-.584,.131,dark,2);oval(-.532,-.584,.102,dim,1)
 for z in [-1.096,1.017,1.632]:line([(z-.081,-.283),(z,-.825),(z+.119,-1.21)],2)
 for j in range(6):line([(1.133,-.469-j*.043),(1.419,-.469-j*.043)],4,rubber,40)
 label(.296,-.582,'SEA   /   19',18,dim)
ink.save(R/'Inlay.png');height.save(R/'Joints.png')
