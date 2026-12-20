# Instrument bridge. All bezel dimensions share the same datum.
def screw(x,y,z,r=.005):
 button('insert','Steel',x,y,z+.011,r*1.45,.014)
 button('bolt','Chrome',x,y,z-.002,r,.004)
 button('hex','Recess',x,y,z-.005,r*.46,.002)
def knob(x,y,z,r=.024):
 button('washer','Recess',x,y,z+.011,r*1.17,.019)
 button('dial','Steel',x,y,z-.005,r,.027)
 button('face','Trim',x,y,z-.031,r*.89,.004)
 panel('dial index','Ivory',x,y+r*.45,z-.036,.0028,r*.66,.002)
def trayface(n,m,outline,z,d,bevel):
 # Extruded beveled fascia, assembled with a stiffening return.
 q=np.array(outline)
 if (np.cross(np.r_[q[1]-q[0],0],np.r_[q[2]-q[1],0]))[2]<0:q=q[::-1]
 a=q.mean(0)
 loops=[]
 for f,dz in [(.003,0),(.947,0),(1-bevel,0),(1,-.001),(1.012,.008),(1.012,d-.005),(.997,d),(.003,d)]:
  loops.append(np.column_stack([a+(q-a)*f,np.full(len(q),z+dz)]))
 grid('Flight • '+n,m,loops,reverse=True,wrap=True,smooth=False)
def symmetric(line):return [(-x,y) for x,y in line[::-1]]+line
outer=symmetric([(.327,1.249),(.367,1.238),(.391,1.224),(.404,1.215),(.431,1.006),(.456,.978),(.533,.926),(.533,.779),(.16,.783),(.129,.746),(.123,.461)])
trayface('cast bridge','Trim',outer,3.348,.112,.024)
# Continuous glare shield above the cluster, hollow edge welt.
sections=[]
for z,w,y,h in [(3.287,.383,1.271,.029),(3.295,.395,1.283,.042),(3.317,.4,1.287,.051),(3.494,.391,1.274,.135),(3.765,.378,1.226,.196),(4.02,.345,1.132,.21),(4.272,.305,1.023,.29),(4.73,.224,.838,.153),(5.15,.121,.755,.085)]:
 sections.append([[w*t,y-h*k,z] for t,k in [(-1.03,1.2),(-1.03,.89),(-1.01,.59),(-.956,.24),(-.898,.081),(-.793,.019),(-.5,0),(0,0),(.5,0),(.793,.019),(.898,.081),(.956,.24),(1.01,.59),(1.03,.89),(1.03,1.2)]])
grid('Flight • sun hood','Pad',sections)
pipe('Flight • hood welt','Rubber',sections[0],.011,12)
for s in [-1,1]:
 grid('Flight • hood wall','Trim',[[r[0 if s<0 else -1],[r[0 if s<0 else -1][0],.758,r[0][2]]] for r in sections],reverse=s>0)
# Display, backing flange, retention screws, glass and two groups of soft keys.
panel('cluster','Cuff',0,1.096,3.331,.753,.318,.048)
panel('inset','Rubber',0,1.129,3.303,.722,.238,.026)
panel('edge','Steel',0,1.129,3.291,.694,.224,.009)
panel('MFD','Display',0,1.129,3.284,.68,.212,.009)
for s in [-1,1]:
 for y in [.956,1.013,1.116,1.213,1.247]:screw(.37*s,y,3.302,.004)
 for x in [.114,.297]:screw(x*s,1.248,3.303,.0034)
 for j in range(4):
  x=s*(.098+.0695*j)
  panel('key frame','Steel',x,.975,3.303,.068,.055,.015)
  panel('engraving','Keys'+str(j),x,.986,3.293,.063,.026,.006)
  panel('soft key','Rubber',x,.96,3.287,.056,.015,.022)
  panel('key catch','Blade',x,.96,3.277,.04,.003,.003)
panel('central pedestal','Trim',0,.719,3.315,.234,.45,.117)
panel('pedestal trim','Steel',0,.751,3.235,.215,.377,.057)
panel('data box','Rim',0,.875,3.196,.208,.125,.034)
panel('message recess','Readout',0,.899,3.174,.172,.054)
for x in np.linspace(-.079,.079,9):
 for y in [.835,.856]:panel('keypad','Ivory',x,y,3.172,.014,.014,.019)
panel('horizon mount','Trim',0,.719,3.193,.189,.158,.038)
panel('standby','Standby',.02,.722,3.166,.116,.124,.018)
knob(-.06,.721,3.17,.021)
for s in [-1,1]:
 for y in [.927,.818,.785,.648]:screw(.091*s,y,3.176,.004)
 # Planar angled shoulders carry switches to the side tub
 panel('switch box','Cuff',s*.413,.817,3.257,.196,.232,.173)
 # Fair the side racks into the shoulder and continue the seams to the cockpit wall.
 block('Flight • rack foot','Trim',(s*.41,.685,3.182),(.191,.091,.275))
 block('Flight • console edge','Rim',(s*.51,.674,2.76),(.023,.065,.794))
 panel('seal','Rubber',s*.413,.826,3.17,.188,.216,.014)
 outline=[(.304,.86),(.377,1.151),(.408,1.107),(.436,1.014),(.466,.976),(.542,.94),(.565,.897),(.565,.645),(.317,.645)]
 trayface('shoulder','Rim',[(s*x,y) for x,y in outline],3.313,.08,.025)
 line=np.array([[s*x,y,3.31] for x,y in outline[1:8]])
 pipe('Flight • shoulder seal','Rubber',line,.006,10)
 screw(s*.519,.911,3.308)
 screw(s*.443,.953,3.308)

 panel('switch face','ConsoleL' if s<0 else 'ConsoleR',s*.413,.826,3.162,.178,.204,.022)
 for x in [.338,.488]:
  for y in [.739,.912]:screw(s*x,y,3.15)
 if s<0:
  for x in [.362,.425]:
   panel('slot','Trim',-x,.855,3.144,.046,.055)
   panel('switch','Steel',-x,.852,3.126,.04,.039,.027)
   panel('strip','Ivory',-x,.846,3.112,.026,.004,.004)
  for x in [.362,.425]:
   button('socket','Recess',-x,.775,3.152,.016)
   bar('Flight • toggle','Chrome',(-x,.775,3.143),(-x,.793,3.099),.006)
 else:
  panel('annunciator','Recess',s*.413,.826,3.146,.135,.168,.016)
  panel('signals','Status',s*.413,.826,3.135,.117,.152,.009)
  for xx in [.339,.487]:
   for y in np.linspace(.764,.89,6):button('rim button','Steel',xx,y,3.141,.009,.013)
 panel('instrument cheek','Rim',s*.403,1.006,3.319,.059,.139,.062)
 knob(s*.404,.97,3.282,.019)
 if s>0:
  panel('throw','Rubber',.402,1.038,3.281,.036,.054,.023)
  panel('guard','Rescue',.402,1.037,3.252,.024,.042,.044)
  for j in range(4):
   panel('caution','Band',.388+.009*j,1.069,3.285,.004,.009,.009)
 else:button('lamp','Band',-.403,1.033,3.294,.013,.023)
 # Inner sidewalls, lined console tops and sill rail
 wall=[]
 for z in np.linspace(1.6,4.14,64):
  x,y,z=glazing(z,pi/2)
  wall.append([[s*(x-.017),y,z],[s*(x-.038),y-.009,z],[s*.527,.774,z],[s*.531,.392,z]])
 grid('Flight • tub liner','Trim',wall,reverse=s>0)
 pipe('Flight • edging','Rubber',[r[1] for r in wall],.014)
 panel('wing root cover','Trim',s*.233,.827,3.32,.189,.194,.082)
 panel('rheostat plate','Steel',s*.228,.839,3.268,.181,.149,.031)
 panel('control panel','DeckL' if s<0 else 'DeckR',s*.228,.839,3.249,.165,.139,.012)
 for x in [.189,.259]:knob(x*s,.819,3.238,.02)
 for x in [.152,.303]:
  for y in [.772,.902]:screw(x*s,y,3.251,.0036)
 for j in range(4):
  panel('breaker','Rubber',s*(.178+.033*j),.87,3.236,.022,.018,.018)
 # Curved grab handles mounted at both ends.
 path=front(.53,-.745)
 points=[]
 for i,k in [(27,0),(27,.027),(28,.051),(29,.064),(32,.067),(38,.067),(41,.059),(42,.034),(42,0)]:
  p=path[60+i*s];points.append(p+[-k*s,-k*.43,-k*.94])
 pipe('Flight • grab handle','Trim',points,.014,14)
 for i in [27,42]:
  p=path[60+i*s];button('boss','Steel',p[0],p[1],p[2]+.004,.021,.012)
for s in [-1,1]:
 block('Flight • rail surround','Trim',(s*.436,.665,2.84),(.175,.039,.579))
 block('Flight • rail top','Rim',(s*.436,.688,2.84),(.163,.016,.536))
 for x in [.375,.494]:
  for z in [2.61,3.08]:bar('Flight • plate bolt','Steel',(s*x,.691,z),(s*x,.7,z),.006,n=10)
for i in range(3):
 for j in range(3):
  x=.384+.049*i;z=2.818+j*.093
  bar('Flight • connector','Rubber',(x,.693,z),(x,.71,z),.014)
  bar('Flight • breaker','Chrome',(x,.705,z),(x,.731,z-.009),.005)
block('Flight • throttle track','Cuff',(-.436,.706,2.873),(.144,.052,.367))
block('Flight • slot','Recess',(-.436,.732,2.873),(.05,.009,.351))
bar('Flight • throttle','Chrome',(-.436,.725,2.854),(-.436,.855,2.886),.014)
bar('Flight • lever grip','Rubber',(-.505,.854,2.886),(-.379,.854,2.886),.033)
# Bridge the base of the hoop to the tub with a riveted foot and elastomer seal.
for s in [-1,1]:
 x,y,z=glazing(archZ,s*pi/2)
 for mat,step in [('Rubber',0),('Rim',.009)]:
  q=np.array([x-s*.034,y+.026+step,z])
  block('Flight • socket flange',mat,q,[.103 if step==0 else .097,.024,.161 if step==0 else .151],bev=.008)
 block('Flight • pillar shoe','Trim',[x-.029*s,y+.066,z],[.085,.061,.105])
 for k in [-1,1]:
  xc=x-.036*s
  bar('Flight • shoe bolt','Steel',[xc,y+.043,z+.065*k],[xc,y+.055,z+.065*k],.008,n=8)
 # Low-profile rails and hinged rudder pedals
 block('Flight • heel rest','Rubber',(s*.213,.224,3.293),(.196,.049,.562))
 for i in range(4):block('Flight • tread','Cuff',(s*.213,.251,3.19+.064*i),(.157,.011,.022))
 bar('Flight • pedal link','Steel',(s*.213,.222,3.511),(s*.213,.402,3.366),.022)
 block('Flight • pedal','Steel',(s*.213,.411,3.367),(.167,.146,.039))
 for i in range(5):panel('pedal grip','Rubber',s*.213,.358+i*.026,3.346,.142,.013,.009)
 # Stitched side pads close the gap between rail and seat.
 block('Flight • armrest','Pad',(s*.429,.7,2.386),(.177,.094,.415),bev=.041)
 pipe('Flight • armrest welt','Trim',[[s*.346,.726,2.214],[s*.346,.726,2.56],[s*.36,.726,2.591],[s*.49,.726,2.591]],.005)
for x in [-.494,-.378]:
 for k in range(10):
  block('Flight • detent','Ivory',(x,.733,2.755+.031*k),(.019 if k%3==0 else .011,.005,.003),bev=.001)
bar('Flight • end cap','Steel',(-.386,.854,2.886),(-.373,.854,2.886),.026)
bar('Flight • slew','Recess',(-.376,.854,2.886),(-.364,.854,2.886),.016)
# A flared boot, contoured grip and thumb shelf.
furnishing('Flight • boot','Rubber',[(.192,0,2.976,.102,.104),(.313,0,2.976,.104,.105),(.339,0,2.976,.097,.103),(.35,0,2.976,.068,.075),(.38,0,2.958,.077,.083),(.413,0,2.937,.039,.048),(.433,0,2.934,.034,.04)])
bar('Flight • stick bush','Steel',(0,.563,2.903),(0,.611,2.902),.037)
bar('Flight • stick','Cuff',(0,.36,2.951),(0,.643,2.896),.026)
furnishing('Flight • grip','Rubber',[(.589,0,2.896,.035,.04),(.599,0,2.896,.056,.049),(.617,0,2.896,.062,.052),(.639,0,2.889,.036,.039),(.701,0,2.88,.031,.04),(.75,0,2.89,.044,.041),(.766,-.008,2.886,.065,.044),(.817,-.012,2.887,.063,.045),(.827,-.012,2.887,.048,.037),(.834,-.013,2.888,.001,.001)])
button('hat rim','Steel',.013,.792,2.845,.019,.009)
button('trim hat','Cuff',.013,.792,2.838,.015)
button('trim ring','Recess',-.046,.791,2.845,.017,.012)
button('thumb','Rescue',-.046,.791,2.835,.012,.011)
bar('Flight • trigger','Steel',(.003,.751,2.919),(.003,.697,2.936),.008)
