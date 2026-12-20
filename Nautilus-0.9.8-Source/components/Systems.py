from Motion import stations
def bar(name,mat,a,b,r,zone='',n=16):
 a=np.array(a);d=np.array(b)-a;length=np.linalg.norm(d);e=min(r*.18,length*.11)
 lathe(name,mat,a,d,[(0,.0002),(0,r*.84),(e,r),(length-e,r),(length,.84*r),(length,.0002)],n,zone)
def block(name,mat,center,sz,zone='',basis=None,bev=.007):
 c=np.array(center);b=np.eye(3) if basis is None else np.array(basis);d=np.array(sz)*.5
 h=min(bev,min(d)*.42)
 # Bevel a closed cuboid without overlapping faces.
 points={};verts=[];faces=[]
 for axis in range(3):
  i,j=(axis+1)%3,(axis+2)%3
  for sign in [-1,1]:
   indices=[]
   for u in [-d[i],-d[i]+h,d[i]-h,d[i]]:
    row=[]
    for v in [-d[j],-d[j]+h,d[j]-h,d[j]]:
     p=np.zeros(3);p[axis]=sign*d[axis];p[i]=u;p[j]=v
     key=tuple(p)
     if key not in points:
      q=np.clip(p,h-d,d-h);points[key]=len(verts);verts.append(c+(q+h*unit(p-q))@b)
     row.append(points[key])
    indices.append(row)
   for a in range(3):
    for f in range(3):
     poly=[indices[a][f],indices[a+1][f],indices[a+1][f+1],indices[a][f+1]]
     faces.append(poly[::sign])
 mesh(name,mat,verts,faces,False,zone)
for leg,(x,z,w,l,y,k,h,a,length,r) in stations.items():
 fore=leg=='F';yz=h-length;zone=leg+'S';wheel=leg+'W';fork=leg+'T'
 def point(dx,dy,dz=0):return np.array([x+dx,h+dy,a+dz])
 for s in [-1,1]:
  door=leg+'D'+('R' if s>0 else 'L')
  basis=np.array([[1.,0,0],[0,1.,-k],[0,k,1.]])/np.array([[1],[np.hypot(1,k)],[np.hypot(1,k)]])
  width=w-.026
  def leaf(dx,dy,dz):return [x+s*dx,y+k*dz+dy,z+dz]
  block('Bay • split door','Keel',leaf(width/2+.002,.009,0),[width,.026,(2*l-.062)*np.hypot(1,k)],door,basis)
  block('Bay • inner face','Cuff',leaf(width*.51,.029,0),[width*.74,.02,(2*l-.15)*np.hypot(1,k)],door,basis)
  for t in [-.67,0,.67]:
   block('Bay • web','Steel',leaf(width*.5,.042,t),[width*.71,.017,.042],door,basis)
   bar('Bay • hinge','Steel',leaf(w-.023,.002,t-.062),leaf(w-.023,.002,t+.062),.015,door)
   block('Bay • hinge seat','Cuff',leaf(w+.003,.01,t),[.045,.035,.08],'',basis)
  for t in [-.7,-.39,.39,.7]:
   block('Well • rib','Cuff',leaf(w-.003,(-.105-y-k*t)/2,t),[.022,-.105-y-k*t,.037])
  bar('Well • service line','Steel',leaf(w-.016,.147,-.76),leaf(w-.016,.147,.76),.012)
  block('Well • mount','Steel',point(s*(w-.038),(-.086-h)/2),[.086,-h-.04,.19])
 bar('Well • bearing','Cuff',point(-w+.026,0),point(w-.026,0),.078)
 bar('Leg • pivot','Steel',point(-.15,0),point(.15,0),.088,zone)
 bar('Leg • cylinder','Ivory',point(0,0),point(0,-length*.50),.069,zone)
 for f in [.12,.39,.49]:bar('Leg • collar','Steel',point(0,-length*f),point(0,-length*f-.031),.081,zone)
 bar('Leg • chrome','Chrome',point(0,-length*.39),point(0,-length+r+.018),.046,fork)
 bar('Leg • crosshead','Ivory',point(-.15,-length+r+.056),point(.15,-length+r+.056),.044,fork)
 for s in [-1,1]:
  side=s*(.109 if fore else .133)
  bar('Leg • fork','Ivory',point(side,-length+r+.056),point(side,-length),.029,fork)
  bar('Leg • cap','Steel',point(side,-length),point(side+s*.032,-length),.052,fork)
 bar('Leg • axle','Chrome',point(-.148,-length),point(.148,-length),.033,fork)
 C=point(0,-length);width=.071 if fore else .096
 lathe('Wheel • tire','Rubber',C,[1,0,0],[(width*t,r*j) for t,j in [(-1,.5),(-1,.754),(-.89,.886),(-.69,.975),(-.42,1),(-.23,1),(-.2,.978),(-.145,.978),(-.115,1),(.115,1),(.145,.978),(.20,.978),(.23,1),(.42,1),(.69,.975),(.89,.886),(1,.754),(1,.5),(-1,.5)]],56,wheel)
 bar('Wheel • brake','Recess',C-[width,0,0],C+[width,0,0],r*.512,wheel,40)
 for s in [-1,1]:
  lathe('Wheel • rim','Ivory',C,[s,0,0],[(width*.98,r*.512),(width+.009,r*.505),(width+.01,r*.463),(width+.001,r*.437),(width+.001,r*.24),(width+.017,r*.204),(width+.017,.01)],36,wheel)
  for t in np.arange(8)*pi/4:
   u=C+[s*(width+.001),r*.35*np.sin(t),r*.35*np.cos(t)]
   bar('Wheel • lug','Steel',u,u+[s*.007,0,0],r*.043,wheel,8)
# Flight deck hardware. Facing aft toward pilot.
def panel(name,mat,x,y,z,w,h,d=.018):block('Flight • '+name,mat,(x,y,z),(w,h,d),bev=.004)
def button(name,mat,x,y,z,r,l=.013):
 bar('Flight • '+name,mat,(x,y,z),(x,y,z-l),r,n=14)
exec((R/'Cabin.py').read_text(encoding='utf8'))
exec((R/'Cassette.py').read_text(encoding='utf-8'))
# Deep frames, stringers, ribs and equipment. Keep steerable gear volumes open.
from Form import dimensions
def beam(a,b,w=.04,h=.052,mat='FrameAlloy'):
 a=np.array(a);b=np.array(b);v=unit(b-a)
 up=np.eye(3)[np.argmin(abs(v))];u=unit(np.cross(v,up))
 block('Structure • beam',mat,(a+b)/2,[w,h,np.linalg.norm(b-a)+.009],basis=[u,np.cross(v,u),v],bev=.002)
def run(seq,*args):
 for a,b in zip(seq,seq[1:]):beam(a,b,*args)
def beamring(x,y,z,w,h):
 points=[[x+w*np.cos(t),y+h*np.sin(t),z] for t in np.linspace(0,2*pi,15)]
 run(points,.034,.041)
zs=[-4.48,-3.93,-3.36,-2.8,-2.23,-1.75,-1.19,-.61,-.07,.5,.965,1.47,2.01,2.55,3.08,3.62,4.17,4.68,5.14,5.54,5.89,6.02]
def frame(z):
 w,c,h,d=map(float,dimensions(z))
 upper=c+h-.135
 base=c-d+.14
 if 2.1<z<4.14:base=-.037
 side=[(.0,base),(.4*w,base+.09*d),(.74*w,base+.235*d),(.903*w,max(base+.075,c-.22*d)),(.843*w,c+.115*h),(.788*w,c+.48*h),(.59*w,c+.733*h)]
 cockpit=.94<z<4.97
 if cockpit:side=[(max(.586,a) if b>.17 else a,b) for a,b in side]
 return np.array([(-a,b,z) for a,b in reversed(side[1:])]+[(a,b,z) for a,b in side]+([] if cockpit else [(0,upper,z),(-side[-1][0],side[-1][1],z)]))
frames=[frame(z) for z in zs]
for row in frames:run(row,.036,.049)
for k in [2,3,5,7,9,10]:run([row[k] for row in frames],.035,.035)
for s in [-1,1]:
 for n in range(3):
  pipe('Structure • loom','Cable' if n==0 else 'Rubber',np.array([[s*(.615+.044*n),.207,z] for z in [-3.5,-2.8,-2.,-.82,.96,1.56]]),.014,8)
 for z in [-3.29,-2.18,-1.084,-.03]:
  block('Structure • rack','Cuff',(s*.618,.324,z),(.342,.31,.554))
  block('Structure • terminal','Steel',(s*.618,.483,z),(.269,.036,.425))
 # Nacelle barrel follows the changing intake center.
 def ctr(z):return np.array([s*np.interp(z,[-2.31,-.3,1.6],[2.235,1.944,1.91]),.535,z])
 for a,b,r,m in [(-1.996,-1.51,.372,'Steel'),(-1.51,-.56,.47,'Cuff'),(-.56,.893,.507,'Steel'),(.893,1.451,.458,'Cuff')]:
  bar('Structure • engine',m,ctr(a),ctr(b),r,n=32)
 for z in [-1.971,-1.51,-.7,.03,.77,1.36]:
  c=ctr(z);beamring(*c,.543,.528)
  beam([s*.82,.41,z],c,.075,.094)
  bar('Structure • band','FrameAlloy',ctr(z-.025),ctr(z+.025),.515 if z>-.6 else .473,n=32)
 for t in [-.6,0,.6]:
  pipe('Structure • harness','Cable' if t==0 else 'Rubber',[ctr(z)+[s*.52*np.sin(t),.52*np.cos(t),0] for z in [-1.73,-.41,.78,1.36]],.018,8)
 # Float stations wrap around each gear bay.
 for z in [-1.955,-1.55,-1.07,-.57,-.21,.33,.92,1.52,2.03]:
  if z<0:
   run([[s*.987,-.685,z],[s*1.218,-.82,z],[s*1.248,.014,z],[s*1.901,.014,z],[s*1.911,-.842,z]],.043,.048)
  else:beamring(1.509*s,-.395,z,.34,.556 if z<1.5 else .319)
 for x in [1.237,1.907]:beam([s*x,-.681,-1.924],[s*x,-.681,1.21])
 xs=np.linspace(2.46,6.031,13)
 def wingpoint(x,f):
  aft,front,height,thick=curve(x,[(2.13,-2.62,1.61,.431,.275),(3.04,-2.44,.864,.428,.189),(4.23,-2.44,.067,.447,.13),(5.42,-2.33,-.762,.572,.086),(6.07,-2.3,-1.327,.735,.065)])
  return [s*x,float(height)+.015,float(aft+(front-aft)*f)]
 for f in [.218,.542,.809]:run([wingpoint(x,f) for x in xs],.049,.057)
 for x in xs:
  beam(wingpoint(x,.133),wingpoint(x,.894),.036,.066)
 for z in [-5.61,-5.14,-4.62,-4.08,-3.49,-2.945]:
  if z> -5.42:beam([s*.51,.364,z],[s*1.34,.364,z])
 beam([s*1.29,.373,-5.792],[s*1.221,.374,-2.655],.085,.085)
 def fin(y,f):
  t=(y-.41)/2.38;return [s*(1.236+.978*t+.079*np.sin(pi*t)),y,(-5.93-.528*t)*(1-f)+f*(-2.81-2.655*t-.22*np.sin(t*pi))]
 for y in np.linspace(.554,2.65,9):beam(fin(y,.12),fin(y,.87))
 for f in [.18,.53,.81]:run([fin(y,f) for y in np.linspace(.46,2.643,9)])
 for f in [.31,.71]:
  run([[s*x,y,z+f*span] for x,y,z,span in [(1.04,.53,-5.68,1.93),(1.315,.69,-6.02,2),(1.89,1.18,-6.21,1.6),(2.86,1.36,-6.37,1.05),(3.1,1.39,-6.32,.8)]])
 for x in np.linspace(1.922,2.876,5):
  y=np.interp(x,[1.89,2.86,3.1],[1.18,1.36,1.39]);beam([s*x,y,-6.023],[s*x,y,-5.44])
bar('Structure • aft core','Steel',(0,.353,-4.666),(0,.353,-2.1),.397,n=36)
for z in np.arange(-4.64,-2.12,.367):bar('Structure • compression ring','FrameAlloy',(0,.353,z),(0,.353,z+.057),.44,n=32)


# Four load paths through the center section and tail
for s in [-1,1]:
 beam([s*.784,.234,-3.33],[s*.216,.274,-3.33],.082,.085)
 beam([s*1.23,.36,-4.47],[s*1.329,.718,-4.52],.068,.074)
 beam([s*1.329,.718,-4.52],[s*1.54,1.096,-4.54],.064,.063)
 beam([s*1.238,-.48,-1.955],[s*1.238,-.48,-1.526],.051,.067)
 beam([s*1.17,-.395,2.03],[s*1.17,-.395,1.49],.05,.053)
 beam([s*.61,.462,1.47],[s*1.113,.32,1.47],.064,.062)
 # Gear-bay frames land on the suspension side plates under the deck.
 beam([s*1.24,-.269,-1.55],[s*1.413,-.269,-1.55],.049,.054)
