# Azimuthally continuous shaped radome. The mounting land follows the hull triangles.
theta=np.linspace(0,2*pi,160,endpoint=False)
def sp(a):return np.sign(a)*np.abs(a)**.842
rx=.708*sp(np.cos(theta))*(1-.089*np.sin(theta))
rz=.939*sp(np.sin(theta))
def sample(r):
 return np.array([trace(x*r,-.858+z*r) for x,z in zip(rx,rz)])
raw=sample(1.008)
for _ in range(6):raw[:,1]=.5*raw[:,1]+.25*(np.roll(raw[:,1],1)+np.roll(raw[:,1],-1))
def band(n,m,path):
 grid('Picket • '+n,m,np.array(path),True,True)
def rim(r,lift,fraction):
 base=raw[:,1];level=1.805-.027*rz
 return np.stack([r*rx,base+(level-base)*fraction+lift,-.858+rz*r],1)
gasket=sample(1.06)
band('scarf gasket','Rubber',[gasket-[0,.017,0],gasket+[0,.007,0],sample(1.045)+[0,.014,0],sample(1.016)+[0,.018,0]])
band('flange','Rim',[sample(1.047)+[0,.009,0],sample(1.041)+[0,.019,0],sample(1.024)+[0,.023,0],rim(.988,.046,.045),rim(.966,.044,.104),rim(.958,.039,.133)])
band('collar','Frame',[rim(.984,.026,.095),rim(.946,.044,.17),rim(.909,.018,.53),rim(.901,.017,.63),rim(.892,.02,.7)])
band('split','Rubber',[rim(.892,.02,.7),rim(.89,.018,.716),rim(.873,.018,.783)])
band('upper land','Steel',[rim(.869,.004,.74),rim(.876,.023,.773),rim(.866,.023,.803),rim(.861,.018,.827)])
cap=[rim(.878,.014,.787),rim(.853,.01,.791),rim(.852,.025,.866),rim(.835,.027,.942),rim(.808,.026,1)]
for a in np.linspace(.146,pi/2-.013,25):
 r=.811*np.cos(a)
 cap.append(np.stack([r*rx,1.827+.181*np.sin(a)-.027*rz*r,-.858+rz*r-.034*np.sin(a)],1))
band('radome','Ceramic',cap)
name,mat,vv,ff,sm,zn=data.pop()
start=len(vv)-160
closing=[[len(vv),start+(j+2)%160,start+j+1,start+j] for j in range(0,160,2)]
mesh(name,mat,np.vstack([vv,[0,2.008,-.892]]),np.vstack([ff,closing]))
for j in range(0,160,10):
 p=rim(1.006,.033,.032)[j];u=unit(np.array([rx[j]*.59,1,rz[j]*.35]))
 bar('Picket • flange bolt','Steel',p-u*.011,p+u*.006,.012,n=10)
 bar('Picket • socket','Recess',p+u*.005,p+u*.007,.005,n=6)

band('retainer back','Cuff',[rim(.923,.011,.43),rim(.89,.011,.635),rim(.871,.012,.763),rim(.848,.022,.815)])
