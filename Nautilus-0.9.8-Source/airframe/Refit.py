# Run in a private namespace for the shared loft tools.
def fabricate():
 from pathlib import Path
 from Form import wing_section
 d={'__file__':'Parts.py'}
 exec(Path('../components/Parts.py').read_text(encoding='utf8').split('body=np.')[0],d)
 exec(Path('../components/Systems.py').read_text(encoding='utf8').split('for leg,')[0],d)
 exec(Path('../components/Systems.py').read_text(encoding='utf8').split('def beam(')[1].split('def run')[0].join(['def beam(','']),d)
 B,L,D,H=d['block'],d['lathe'],d['disk'],d['beam']
 # Spar flanges, rib webs, service runs and hinge knuckles
 for side in [-1,1]:
  xs=np.linspace(2.74,6.06,16)
  def pos(x0,t,h):
   a,b,y,r=wing_section(x0)
   return [side*x0,y+r*(h+.18*np.sin(np.pi*t)),a+t*(b-a)]
  for u0,u1 in zip(xs,xs[1:]):
   for t in [.38,.72]:
    for h in [-.59,.59]:H(pos(u0,t,h),pos(u1,t,h),.026,.024,'Steel')
    H(pos(u0,t,-.52),pos(u1,t,.52),.016,.02)
   for t in [.38,.55,.72]:H(pos(u0,t,-.54),pos(u0,t,.54),.019,.022)
   for h in [-.58,.58]:H(pos(u0,.38,h),pos(u0,.8,h),.019,.024)
   for t in [.43,.48]:d['bar']('Structure','Cable' if t==.43 else 'Rubber',pos(u0,t,0),pos(u1,t,0),.009,n=8)
  for xx in [3.21,3.97,4.48,5.39,5.71]:
   p=pos(xx,.4,0);p[2]=-1.916
   for i in [-1,0,1]:D('Structure','Inconel' if i else 'Steel',(p[0]+i*.072-.034,p[1],p[2]),(1,0,0),.068,.068)
  for z0 in np.arange(-1.81,1.33,.21):
   cx=side*np.interp(z0,[-2.31,-.3,1.6],[2.235,1.944,1.91])
   r=np.interp(z0,[-1.81,-1.51,-.56,.893,1.35],[.395,.482,.518,.52,.47])
   L('Structure','Inconel',(cx,.535,z0),(0,0,1),[(0,r-.045),(.004,r),(.026,r),(.031,r-.045)],32)
  for h0 in np.linspace(.15,.94,8):
   X0=lambda h:side*(1.236+h*.978+.079*np.sin(h*np.pi))
   P=lambda h,t:[X0(h),.41+h*2.38,(-5.93-.528*h)*(1-t)+t*(-2.81-2.655*h-.22*np.sin(h*np.pi))]
   H(P(h0,.17),P(h0,.82),.029,.033)
   for t in [.24,.59]:H(P(h0-.113,t),P(h0,t),.033,.035,'Steel')
 return d['data']
parts.extend(fabricate())

