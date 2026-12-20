"""Manufactured trailing edges and aft boom stations. All dimensions in metres."""
import numpy as np
from Form import wing_section,tail_section,edge_radius

def build_aft(add,norms):
 def surface(parent,mat,grid,flip=False,kind='Tooling'):
  P=np.asarray(grid,float)
  m,n=P.shape[:2]
  a=np.arange(m*n).reshape(m,n)[:-1,:-1].ravel()
  q=np.column_stack([a,a+1,a+1+n,a+n])
  if flip:q=q[:,::-1]
  P=P.reshape(-1,3)
  add(parent,kind,mat,P,norms(P,q),np.zeros((len(P),2)),q)

 def edge(s,typ,parent,lo,hi,paint):
  # Extrude across the span, sharing normals only along each individual fold.
  vertical=typ=='fin'
  web=typ=='web'
  span=np.linspace(lo,hi,2+int((hi-lo)/.024))
  if vertical:
   f=np.clip((span-.41)/2.38,0,1)
   a=-5.93-.528*f;b=-2.81-2.655*f-.22*np.sin(f*np.pi)
   h=1.236+f*.978+.079*np.sin(f*np.pi);r=.051+.195*(1-f)**2.4
  else:a,b,h,r=(wing_section if typ=='wing' else tail_section)(span)
  # At the forward end the return is buried in the parent skin.
  if web:
   profile=[(.39,-.036),(.31,.012),(.14,.013),(.016,.015),(-.024,.008),(-.043,-.013),(-.046,-.026)]
   mats=['Gasket','Fold','Plating','Fold','Sill','Inconel']
  else:
   profile=[(.185,-.019),(.158,.002),(.147,.003),(.14,.005),(.108,.004),(.05,.002),(.009,0),(.001,-.005)]
   mats=['Gasket','Inconel','Sill',paint,paint,paint,'Sill']
  def path(sign):
   pts=[]
   for d,extra in profile:
    t=np.clip(d/(b-a),0,1)
    height=h+.18*r*np.sin(t*np.pi)+sign*(edge_radius(t,r,max(d,0),0 if web else 1)+extra)
    pts.append(np.column_stack((s*height,span,a+d) if vertical else (s*span,height,a+d)))
   return pts
  upper,lower=path(1),path(-1)
  grid=np.stack(upper+lower[::-1],1)
  rev=(s>0)!=vertical
  kind='Return' if parent.endswith('_visible') else 'Tooling'
  for j,mat in enumerate(mats+['Fold' if web else 'Steel']+mats[::-1]):
   surface(parent,mat,grid[:,j:j+2],rev,kind)
  for k in (0,-1):
   surface(parent,'Fold',[[p[k] for p in line] for line in (upper,lower)],rev!=(k==0),kind)
  surface(parent,'Fold',[lower[0],upper[0]],not rev,kind)

 # Truncated box sections with explicit corner breaks, a recessed cover and retainers.
 octagon=np.array([(1,.59),(.62,1),(-.62,1),(-1,.59),(-1,-.59),(-.62,-1),(.62,-1),(1,-.59),(1,.59)])
 def boom(s):
  def ring(z,x,y,w,h):
   return np.column_stack((s*(x+octagon[:,0]*w),y+octagon[:,1]*h,np.full(9,z)))
  def join(m,a,b,reverse=False):
   for j in range(8):
    col='Sill' if j%2==0 and m=='Plating' else m
    surface('tail',col,[a[j:j+2],b[j:j+2]],(s<0)!=reverse)
  # Cut back into the existing fairing at the forward station.
  stations=[
   (-6.237,1.395,.552,.123,.131),
   (-6.224,1.395,.552,.137,.145),
   (-6.15,1.395,.556,.161,.169),
   (-6.143,1.395,.556,.162,.17),
   (-6.134,1.395,.556,.159,.167),
   (-6.117,1.395,.556,.164,.172),
   (-6.108,1.395,.556,.173,.181),
   (-5.91,1.4,.551,.238,.246),
   (-5.594,1.4,.507,.288,.303),
   (-5.58,1.4,.505,.285,.301),
   (-5.562,1.4,.502,.289,.304),
   (-5.548,1.4,.5,.297,.312),
   (-4.88,1.382,.386,.35,.384),
   (-4.45,1.36,.31,.377,.398),
   (-4.12,1.354,.28,.343,.354)]
  rings=[ring(*p) for p in stations]
  for mat,a,b in zip(['Sill','Fold','Steel','Gasket','Gasket','Sill','Plating','Plating','Steel','Gasket','Sill','Fold','Fold','Fold'],rings,rings[1:]):
   join(mat,a,b)
  old=rings[0]
  for m,w,z in [('Fold',.107,-6.237),('Inconel',.101,-6.232),('Gasket',.098,-6.225),('Recess',.087,-6.225),('Steel',.081,-6.231),('Fold',.074,-6.231)]:
   nxt=ring(z,1.395,.552,w,w+.008)
   join(m,old,nxt,True);old=nxt
  # Fill each convex even-sided loop without a pole.
  def lid(loop,mat,front):
   for j in range(1,len(loop)-3,2):
    surface('tail',mat,loop[[0,j,j+2,j+1]].reshape(2,2,3),front!=(s>0))
  lid(old,'Plating',False)
  lid(rings[-1],'Fold',True)
  # Angled seat for the fork where the two trailing edges meet the boom.
  # Its forward end lands inside the fin socket.
  seat=[(-6.14,1.412,.679,.079,.05),(-6.127,1.412,.693,.092,.061),
        (-6.06,1.432,.732,.119,.095),(-5.975,1.448,.765,.143,.122),
        (-5.956,1.45,.77,.147,.126),(-5.943,1.451,.77,.143,.122),
        (-5.925,1.452,.77,.144,.123),(-5.909,1.452,.771,.155,.131),
        (-5.55,1.463,.772,.188,.156),(-5.02,1.48,.796,.191,.161),
        (-4.52,1.495,.812,.142,.138),(-4.32,1.5,.807,.086,.067)]
  fork=[ring(*p) for p in seat]
  for color,a,b in zip(['Sill','Fold','Fold','Steel','Gasket','Gasket','Sill','Plating','Plating','Plating','Fold'],fork,fork[1:]):
   join(color,a,b)
  lid(fork[0],'Fold',False);lid(fork[-1],'Fold',True)
  for dx in (-.046,.046):
   for dy in (-.047,.047):
    t=np.linspace(0,2*np.pi,13);t[-1]=0
    def screw(r,z):return np.column_stack((s*(1.395+dx+r*np.cos(t)),.552+dy+r*np.sin(t),np.full(len(t),z)))
    for m,ra,za,rb,zb in [('Inconel',.014,-6.23,.011,-6.235),('Steel',.011,-6.235,.006,-6.235),('Recess',.006,-6.235,.003,-6.23)]:
     surface('tail',m,[screw(ra,za),screw(rb,zb)],s>0)
    lid(screw(.014,-6.23),'Fold',True);lid(screw(.003,-6.23),'Recess',False)

 for s,side in [(-1,'L'),(1,'R')]:
  boom(s)
  edge(s,'web','tail',.598,1.36,'Plating')
  fin='vstab1' if s<0 else 'vstab2'
  for a,b,parent,mat in [(2.95,3.06,'wing1_'+side,'Fold'),(3.06,4.23,'flap_'+side+'_visible','Fold'),(4.23,5.89,'aileron_'+side+'_visible','Fold'),(5.89,6.154,'wingtip_'+side,'Fold')]:
   edge(s,'wing',parent,a+.001,b-.001,mat)
  edge(s,'tail','tail',1.43,2.099,'Plating')
  edge(s,'tail','elevator_'+side+'_visible',2.101,3.192,'Plating')
  edge(s,'fin',fin,.765,1.539,'Fold')
  edge(s,'fin','rudder_visible',1.541,2.788,'Fold')


