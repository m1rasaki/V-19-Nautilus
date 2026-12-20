# Folded shoulder panels. Shared normals run along the extrusion, never across a tooling break.
def hard_surface():
 from Form import curve,edge_radius
 def patch(parent,mat,P,flip=False):
  P=np.asarray(P,float);rows,cols=P.shape[:2];ids=np.arange(rows*cols).reshape(rows,cols)[:-1,:-1].ravel()
  q=np.stack([ids,ids+1,ids+1+cols,ids+cols],axis=1)
  if flip:q=q[:,::-1]
  pts=P.reshape(-1,3)
  uv0=np.indices((rows,cols)).transpose(1,2,0).reshape(-1,2)/np.array([rows-1,cols-1])
  add(parent,'Tooling',mat,pts,norms(pts,q),uv0,q)
 def band(parent,mat,first,last,flip=False):patch(parent,mat,[first,last],flip)
 def fold(parent,stations,colors):
  a=np.array(stations)
  for i,c in enumerate(colors):
   patch(parent,c,a[:,i:i+2],True)
 # Aft bridge. Flat crown, two return flanges and an undercut seal at each shoulder.
 def deck(z):return np.interp(z,[-5.43,-4.89,-3.845,-3.765],[.983,1.033,1.419,1.434])
 def bridge(z,drop=0):
  h=deck(z)-drop
  r=np.interp(z,[-5.43,-4.89,-3.765],[.432,.528,.612])
  w=r+.155
  half=[(r-.017,h),(r,h-.006),(w-.018,h-.124),(w,h-.153),(w+.023,h-.322),(w+.029,h-.342),(w+.029,h-.497)]
  return [[-x,y,z] for x,y in half[::-1]]+[[x,y,z] for x,y in half]
 palette=['Gasket','Sill','Fold','Sill','Plating','Sill']
 for a,b,mat in [(-5.426,-4.909,'Inconel'),(-4.909,-4.889,'Gasket'),(-4.889,-3.854,'Plating'),(-3.854,-3.836,'Gasket'),(-3.836,-3.769,'Fold')]:
  strip=[bridge(a,.007),bridge(a+.005),bridge(b-.005),bridge(b,.007)]
  fold('tail',strip,(palette+[mat]+palette[::-1]) if mat=='Plating' else [mat]*13)
 # Bulkhead from circular nozzle throat into squared-off surround, with radial reveals
 def arch(s,r,z):
  t=np.linspace(0,np.pi,73)
  return [[r*np.cos(v),.36+r*np.sin(v),z] for v in t]
 for r,r1,z,z1,mat in [(.551,.551,-5.344,-5.475,'Recess'),(.551,.562,-5.475,-5.484,'Steel'),(.562,.588,-5.484,-5.484,'Inconel'),(.588,.596,-5.484,-5.473,'Rim'),(.596,.596,-5.473,-5.376,'Throat')]:
  band('tail',mat,arch(0,r,z),arch(0,r1,z1))
 arc=arch(0,.59,-5.427)
 top=bridge(-5.426)
 outline=sorted([(np.arctan2(y-.36,x),np.hypot(x,y-.36)) for x,y,z in top]+[(0,.622),(np.pi,.622)])
 outer=[[np.cos(t)*r,.36+np.sin(t)*r,-5.426] for t,r in zip(np.linspace(0,np.pi,73),np.interp(np.linspace(0,np.pi,73),*zip(*outline)))]
 band('tail','Fold',arc,outer)
 # Recessed service lid. Independent frame, chamfered corners and retained fasteners.
 def lidloop(w,l,k,h,cx=0,cz=-4.373):
  corners=[(-w+k,-l),(w-k,-l),(w,-l+k),(w,l-k),(w-k,l),(-w+k,l),(-w,l-k),(-w,-l+k),(-w+k,-l)]
  return [[cx+x,deck(cz+z)+h,cz+z] for x,z in corners]
 loops=[lidloop(*v) for v in [(.44,.348,.075,-.009),(.44,.348,.075,.009),(.431,.339,.071,.018),(.409,.317,.064,.018),(.402,.31,.061,.007),(.392,.30,.058,.007),(.385,.293,.055,.014)]]
 for i,mat in enumerate(['Gasket','Sill','Fold','Inconel','Gasket','Sill']):
  for j in range(8):band('tail',mat,loops[i][j:j+2],loops[i+1][j:j+2],True)
 for j in range(8):band('tail','Plating',loops[-1][j:j+2],lidloop(.001,.001,.0002,.014)[j:j+2],True)
 for x0 in [-.335,.335]:
  for z0 in [-4.595,-4.151]:
   for r,r1,h,h1,c in [(.027,.026,.013,.018,'Recess'),(.026,.017,.018,.018,'Gasket'),(.017,.013,.018,.021,'Steel'),(.013,.001,.021,.021,'Inconel')]:
    def rim(r,h):return [[x0+r*np.cos(t),deck(z0+r*np.sin(t))+h,z0+r*np.sin(t)] for t in np.linspace(0,2*np.pi,21)]
    band('tail',c,rim(r,h),rim(r1,h1),True)
 # Extruded longitudinal rails on both sides of the tail saddle
 for s in [-1,1]:
  def spine(z):
   cx=np.interp(z,[-5.58,-4.88,-3.53],[1.045,.996,.971])
   h=np.interp(z,[-5.58,-5.32,-4.91,-4.11,-3.72,-3.53],[.62,.754,.811,.792,.742,.657])
   w=np.interp(z,[-5.58,-5.32,-4.05,-3.53],[.062,.223,.248,.068])
   return [[s*(cx+w*a),h+b,z] for a,b in [(-1.09,-.217),(-1.03,-.102),(-.87,-.075),(-.49,-.012),(-.38,0),(.098,0),(.19,-.007),(.64,-.039),(.86,-.12),(.89,-.28)]][::s]
  fold('tail',[spine(z) for z in [-5.58,-5.32,-4.91,-4.11,-3.72,-3.53]],['Gasket','Fold','Fold','Sill','Plating','Sill','Fold','Fold','Gasket'][::s])
  # Canted fin sockets. Four load paths, with the aft break forward of the rudder.
  def boot(y,amount):
   f=(y-.41)/2.38
   cx=1.236+.978*f+.079*np.sin(f*np.pi)
   a=-5.93-.528*f+.146;b=-2.81-2.655*f-.22*np.sin(f*np.pi)
   radius=.051+.195*(1-f)**2.4
   path=[]
   for u in np.linspace(0,1,48):
    z=a+u*(b-a)
    t=(z-(-5.93-.528*f))/(b-(-5.93-.528*f))
    half=edge_radius(np.clip(t,0,1),radius,z+5.93+.528*f)
    center=cx+.18*radius*np.sin(t*np.pi)
    path.append((z,center,half+amount))
   return [[s*(c+d),y,z] for z,c,d in path]+[[s*(c-d),y,z] for z,c,d in path[::-1]]+[[s*(path[0][1]+path[0][2]),y,a]]
  lines=[(.824,-.018),(1.04,.015),(1.078,.024),(1.097,.024),(1.282,.015),(1.296,.011),(1.311,.011),(1.32,-.014)]
  for (h,d),(h1,d1),mat in zip(lines,lines[1:],['Fold','Gasket','Sill','Fold','Sill','Inconel','Gasket']):
   band('vstab1' if s<0 else 'vstab2',mat,boot(h,d),boot(h1,d1),s>0)
  # Recessed intake lip. Elliptical cross section and distinct rolled return.
  def intake(r,depth):
   t=np.linspace(0,2*np.pi,129)
   pw=lambda a:np.sign(a)*abs(a)**(2/2.32)
   x=1.91+(.521+r)*pw(np.cos(t));y=.573+(.474+r)*pw(np.sin(t))
   z=2.276-.188*(x-1.91)+.158*(y-.574)+depth
   return np.column_stack((s*x,y,z))
  profile=[(-.008,-.146),(-.002,-.055),(.018,-.009),(.045,.009),(.099,.009),(.106,.005),(.114,-.023)]
  for (r,d),(r1,d1),mat in zip(profile,profile[1:],['Recess','Throat','Steel','Sill','Rim','Gasket']):
   band('wingroot_F'+('L' if s<0 else 'R'),mat,intake(r,d),intake(r1,d1),s>0)
  # Upper hinge covers, independently mounted to the stationary wing.
  for center in [3.24,3.88,4.54,5.48]:
   def cover(z0,width,raiseBy):
    line=[]
    for du,dv in [(-1,-.023),(-1,0),(-.86,.007),(-.62,.01),(.62,.01),(.86,.007),(1,0),(1,-.023)]:
     x=center+du*width
     a,b,h,r=curve(x,[(2.13,-2.62,1.61,.431,.275),(3.04,-2.44,.864,.428,.189),(4.23,-2.44,.067,.447,.13),(5.42,-2.33,-.762,.572,.086),(6.07,-2.3,-1.327,.735,.065)])
     t=(z0-a)/(b-a)
     height=h+.043+r*(.18*np.sin(t*np.pi)+np.sqrt(1-t)*np.polyval([-1.1,.75,1.64,.21],t))
     line.append([s*x,height+dv+raiseBy,z0])
    return line[::s]
   group=('wing1_' if center<3.88 else 'wing2_')+('L' if s<0 else 'R')
   fold(group,[cover(*t) for t in [(-1.913,.036,-.014),(-1.903,.042,.009),(-1.855,.042,.012),(-1.734,.029,.003),(-1.691,.013,-.015)]],['Gasket','Steel','Sill','Fold','Sill','Steel','Gasket'])
  # Fixed nacelle collars follow the same loft stations as the skin
  def ring(z,dr,bias=0):
   ex,ey,ew,eh=curve(z,[(-3.29,2.36,.439,.655,.626),(-2.84,2.307,.462,.682,.656),(-1.38,2.13,.51,.733,.697),(-.33,1.949,.552,.829,.754),(1.03,1.916,.586,.802,.719),(1.95,1.909,.584,.745,.677),(2.53,1.908,.566,.682,.63)])
   def pw(u):return np.sign(u)*abs(u)**(2/2.78)
   t=np.linspace(0,2*np.pi,113)
   return np.column_stack([s*ex+(ew+dr)*pw(np.cos(t)),ey+(eh+dr)*pw(np.sin(t)),np.full(len(t),z)])
  for center in [-2.533,-2.055,1.854]:
   profile=[(-.053,-.021),(-.053,.006),(-.047,.013),(-.025,.013),(-.019,.005),(-.009,.005),(-.004,.019),(.035,.019),(.042,.011),(.043,-.018)]
   for (d,r),(d1,r1),m in zip(profile,profile[1:],['Recess','Steel','Fold','Inconel','Gasket','Sill','Rim' if center>0 else 'Steel','Inconel','Recess']):
    band('wingroot_F'+('L' if s<0 else 'R'),m,ring(center+d,r),ring(center+d1,r1))
hard_surface()
