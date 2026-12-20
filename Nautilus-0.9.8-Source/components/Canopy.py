from Trace import height_lookup
hulltop=height_lookup(body['v'],body['q'],.18,5.66,1.04)
# Swept canopy. Arc length is concentrated around the two curved end returns.
canopy=[(.398,.001,1.586),(.435,.205,1.59),(.52,.387,1.614),(.77,.574,1.673),(1.23,.706,1.753),(2.35,.779,1.894),(2.945,.774,1.903),(3.71,.711,1.797),(4.45,.609,1.426),(4.9,.493,1.145),(5.24,.336,.939),(5.423,.189,.815),(5.49,.001,.767)]
Zs=.398+(5.49-.398)*(.5-.5*np.cos(np.linspace(0,pi,223)))
Ws,ap=curve(Zs,canopy)
def soften(x,n=4):
 for j in range(n):x=(2*x+np.roll(x,-1,0)+np.roll(x,1,0))*.25
 return x
inner=np.array([hulltop(x,z) for x,z in zip(Ws,Zs)])
base=soften(np.r_[inner,inner[::-1]],9)[:len(inner)]+.053
base=np.maximum(base,inner+.042)
def glazing(z,t):
 w,apex=curve(z,canopy)
 sill=np.interp(z,Zs,base)
 y=sill+np.maximum(.001,apex-sill)*np.maximum(0,np.cos(t))**.882
 return np.stack(np.broadcast_arrays(w*np.sin(t),y,z),-1)
panelZ=Zs[:,None];panelT=np.linspace(-pi/2,pi/2,85)[None,:]
grid('02   Canopy • glazing','Visor',glazing(panelZ,panelT),True)
rail=np.vstack([glazing(Zs,pi/2),glazing(Zs[::-1],-pi/2)])
tangent=unit(np.roll(rail,-1,axis=0)-np.roll(rail,1,axis=0))
across=unit(np.cross([0,1,0],tangent))
def ringout(d):
 p=rail+across*d
 p[:,1]=[hulltop(x,z) for x,_,z in p]
 return p
def sillstrip(n,m,lines):
 grid('03   '+n,m,lines,False,True)
up=np.array([0,1.,0])
seat=ringout(.085)
sillstrip('Hull rebate','Rubber',[ringout(.094)-.012*up,ringout(.093)+.004*up,seat+.009*up,ringout(.042)+.009*up])
sillstrip('Aluminum sill','Rim',[seat+.005*up,seat+.013*up,ringout(.072)+.021*up,ringout(.056)+.025*up,rail+.025*across+.009*up,rail+.014*across+.013*up,rail-.003*across+.008*up])
sillstrip('Inner coaming','Trim',[rail+.009*up,rail-.022*across+.012*up,rail-.043*across-.004*up,rail-.046*across-.079*up,ringout(-.033)-.015*up])
def railpipe(label,m,points,r):
 pipe(label,m,np.vstack([points,points[0]]),r,12)
railpipe('04   Compression seal','Rubber',rail+.011*up,.011)
railpipe('04   Frame return','Frame',rail+.027*across+.006*up,.008)
railpipe('04   Sill bead','Steel',ringout(.061)+.023*up,.0045)
for i in list(range(24,201,9))+list(range(246,423,9)):
 c=rail[i]+.045*across[i];q=seat[i]-rail[i];a=unit(up-across[i]*q[1]/.085)
 c[1]=rail[i,1]+q[1]*.51+.018
 disk('04   Countersunk screw','Steel',c-.009*a,a,.009,.014,12)
 disk('04   Socket','Recess',c+.004*a,a,.003,.002,6)
archZ=3.254
def arch(t):
 return glazing(archZ+.122*np.cos(t),t)
ts=np.linspace(-pi/2,pi/2,121)
def bow(p,width,depth,name):
 # Rounded hat channel extrusion, with dark neoprene returns at each edge.
 n=unit(np.cross(unit(np.gradient(p,axis=0)),[0,0,1]))
 if n[len(n)//2,1]>0:n=-n
 def row(a,z):return p+width*a*n+np.array([0,0,depth*z])
 for mat,profile in [('Rubber',[(-.15,.42),(-.143,-.5),(-.036,-.59),(1.03,-.59),(1.09,-.45),(1.09,.46)]),('Rim',[(-.07,-.55),(-.07,-.65),(.022,-.745),(.912,-.745),(.987,-.659),(.987,-.554)]),('Trim',[(.912,-.661),(1,-.55),(1,.36),(.947,.5),(-.052,.5),(-.09,.365),(-.09,-.58)])]:
  grid(name,mat,[row(*q) for q in profile])
 return row
front=bow(arch(ts),.065,.071,'05   Windscreen • channel')
rear=bow(glazing(1.109+.142*np.cos(ts),ts),.044,.052,'05   Aft bow • channel')
for i in range(2,120,4):
 if abs(i-60) in (26,42):continue
 p=front(.464,-.745)[i]
 disk('05   Washer','Cuff',p+[0,0,.003],[0,0,-1],.009,.006,18)
 disk('05   Bolt','Chrome',p-[0,0,.002],[0,0,-1],.0065,.004,8)
 disk('05   Socket','Rubber',p-[0,0,.005],[0,0,-1],.0036,.002,6)
