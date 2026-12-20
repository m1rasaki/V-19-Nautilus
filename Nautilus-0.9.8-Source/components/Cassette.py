# The fixed bed sits inside the shaped recess. Rail and panel steps follow the skin.
def tray(label,mat,rows):
 a=np.linspace(0,2*pi,81)[:-1]
 curve=lambda v:np.sign(v)*abs(v)**.15
 grid(label,mat,[[[w*curve(np.cos(t)),y,-2.895+l*curve(np.sin(t))] for t in a] for y,w,l in rows],reverse=True,wrap=True)
tray('Picket • sealed bed','Cuff',[(1.284,.519,.802),(1.329,.541,.822),(1.344,.534,.815),(1.348,.502,.782),(1.35,.001,.001)])
for s in [-1,1]:
 block('Picket • guide','Steel',(s*.495,1.366,-2.895),(.058,.053,1.508),bev=.012)
 block('Picket • runner','Recess',(s*.495,1.394,-2.895),(.026,.009,1.353))
 for j in [-1,1]:
  block('Picket • cleat','Chrome',(s*.495,1.387,-2.895+j*.714),(.079,.043,.085))
 block('Picket • seal','Rubber',(s*.415,1.353,-2.895),(.021,.017,1.522))
for t in [-.51,0,.51]:
 block('Picket • service cover','Frame',(0,1.354,-2.895+t),(.77,.018,.484),bev=.007)
 block('Picket • connector','Recess',(0,1.367,-2.895+t),(.19,.011,.079))
tray('Pack • bed seal','Rubber',[(1.346,.412,.746),(1.383,.536,.821),(1.409,.541,.827),(1.432,.543,.829)])
tray('Pack • shouldered bezel','Steel',[(1.41,.537,.817),(1.426,.563,.847),(1.448,.56,.844),(1.455,.546,.839)])
tray('Pack • cassette','Cuff',[(1.445,.548,.841),(1.463,.551,.842),(1.509,.528,.83),(1.542,.498,.808),(1.552,.483,.797),(1.555,.467,.786)])
for s in [-1,1]:
 for j in [-1,0,1]:
  x=.243*s;z=-2.895+j*.529
  idx=(j+1)*2+int(s>0)
  c=[x,1.557,z]
  # Connect the recessed liners to a continuous six-port cover.
  angle=np.linspace(0,2*pi,80,endpoint=False)
  q=np.stack([np.cos(angle),np.sin(angle)],1)
  t=q/np.max(abs(q),axis=1)[:,None]
  per=t*np.array([.243,.2645])+np.array([x,j*.529])
  # Match the rounded return where two outside edges meet.
  for row in per:
   v=(abs(row)-[.366,.674]).clip(min=0)
   if np.linalg.norm(v)>.12:row[:]=np.sign(row)*(abs(row)-v+unit(v)*.12)
  def ring(r,y):return [[x+r*i,y,z+r*k] for i,k in q]
  outer=[[xx,1.55,-2.895+zz] for xx,zz in per]
  grid('Pack • deck','Cuff',[outer,ring(.225,1.553),ring(.209,1.555),ring(.203,1.552)],True,True)
  lathe('Pack • aperture','Recess',c,[0,1,0],[(-.012,.202),(-.006,.215),(.002,.226),(.013,.228),(.025,.222),(.028,.201),(.013,.19),(-.008,.185),(-.014,.175),(-.147,.175),(-.161,.166),(-.162,.001)],64)
  lathe('Pack • inner step','Steel',c,[0,1,0],[(-.029,.18),(-.028,.168),(-.038,.164),(-.044,.178)],56)
  lathe('Pack • inner liner','Throat',c,[0,1,0],[(-.111,.181),(-.119,.153),(-.153,.153),(-.154,.031),(-.163,.021)],56)
  lathe('Pack • lock ring','Steel',c,[0,1,0],[(.007,.226),(.025,.231),(.029,.226),(.029,.208),(.026,.205)],48)
  lathe('Lid'+str(idx),'Blade',c,[0,1,0],[(.024,.001),(.024,.199),(.028,.211),(.043,.209),(.049,.191),(.048,.173),(.044,.166),(.044,.001)],48)
  bar('Lid'+str(idx),'Steel',[x+s*.198,1.601,z-.081],[x+s*.198,1.601,z+.081],.022)
  block('Lid'+str(idx),'Band',(x-s*.152,1.604,z),(.031,.014,.076))
  for sign in [-1,1]:
   block('Pack • hinge ear','Steel',(x+s*.194,1.579,z+sign*.1),(.055,.062,.038))
   bar('Pack • pin','Chrome',(x+s*.194,1.597,z+sign*.086),(x+s*.194,1.597,z+sign*.128),.014)
  block('Pack • receiver','Frame',(s*.507,1.484,z),(.092,.085,.211))
  block('Pack • latch','Blade',(s*.549,1.49,z),(.033,.046,.134))
exec((R/'Saddles.py').read_text(encoding='utf8'))
# Follow the actual exterior skin at the perimeter of the conformal array.
verts=body['v'];fa=body['q']
cen=verts[fa].mean(1);mask=(cen[:,1]>1.13)&(abs(cen[:,0])<.89)&(abs(cen[:,2]+.839)<1.167)
tri=verts[fa[mask][:,[0,1,2,0,2,3]].reshape(-1,3)]
a=tri[:,0];b=tri[:,1]-a;d=tri[:,2]-a;det=b[:,0]*d[:,2]-b[:,2]*d[:,0]
det[np.abs(det)<1e-10]=1e-10
def trace(x,z):
 u=((x-a[:,0])*d[:,2]-(z-a[:,2])*d[:,0])/det
 t=((z-a[:,2])*b[:,0]-(x-a[:,0])*b[:,2])/det
 hit=(u>-.0001)&(t>-.0001)&(t+u<1.0001)
 y=(a[:,1]+b[:,1]*u+d[:,1]*t)[hit].max()
 return [x,y+.001,z]
exec((R/'Dorsal.py').read_text(encoding='utf-8'))
