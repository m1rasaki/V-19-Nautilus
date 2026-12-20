# Formed wing saddles. Sample the lower airfoil instead of pushing the rails through it.
underside=height_lookup(body['v'],body['q'],-2.15,.16,5.67,False)
for s in [-1,1]:
 side='R' if s>0 else 'L'
 for x,h,z in [(3.11,-.036,-.50),(4.12,.08,-.8),(5.28,.31,-1.34)]:
  angle=np.linspace(0,2*pi,64,endpoint=False)
  oval=lambda u:np.sign(u)*abs(u)**.55
  def base(w,l,offset):
   return np.array([[s*x+w*i,underside(s*x+w*i,z+l*j)-offset,z+l*j] for i,j in zip(oval(np.cos(angle)),oval(np.sin(angle)))])
  def lower(w,l,y):
   return [[s*x+w*i,h+y,z+l*j] for i,j in zip(oval(np.cos(angle)),oval(np.sin(angle)))]
  grid('Pylon • isolator '+side,'Rubber',[base(.112,.542,-.009),base(.111,.541,.006),base(.096,.513,.009)],wrap=True)
  grid('Pylon • load plate '+side,'Rim',[base(.104,.528,.006),base(.099,.522,.013),base(.083,.505,.02),base(.072,.473,.021)],wrap=True)
  grid('Pylon • rack '+side,'Frame',[base(.081,.503,.016),base(.066,.489,.03),base(.05,.455,.048),lower(.049,.405,.024),lower(.062,.431,.007),lower(.063,.431,-.013),lower(.059,.427,-.021),lower(.001,.002,-.021)],wrap=True)
  block('Pylon • shoe '+side,'Steel',(s*x,h-.026,z),(.11,.021,.732))
  for off in [-.28,.28]:
   for j in [-1,1]:
    xx=s*x+j*.09;yy=underside(xx,z+off)
    bar('Pylon • stud '+side,'Chrome',(xx,yy-.009,z+off),(xx,yy-.022,z+off),.006,n=8)
