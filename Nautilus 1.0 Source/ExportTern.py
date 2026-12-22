"""Export the same Tern geometry, enamel and folding joints as an editable GLB."""
from TernModel import joints,pose,groups,palette,texture
import numpy as np,struct,json
from pathlib import Path
g=dict(asset=dict(version='2.0',generator='V-19 Tern'),scene=0,scenes=[dict(nodes=[0])],
       nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[],animations=[])
buf=bytearray()
def view(b):
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
 buf.extend(b);buf.extend(bytes(-len(buf)%4))
 return len(g['bufferViews'])-1
def data(a,fmt='VEC3',index=False):
 a=np.ascontiguousarray(a,dtype='<I' if index else '<f')
 g['accessors'].append(dict(bufferView=view(a.tobytes()),type=fmt,count=len(a),
  componentType=5125 if index else 5126,min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist()))
 return len(g['accessors'])-1
def q(x,y,z):
 a,b,c=np.radians([-x,-y,z])/2
 ca,cb,cc=np.cos([a,b,c]);sa,sb,sc=np.sin([a,b,c])
 return [cb*sa*cc+sb*ca*sc,sb*ca*cc-cb*sa*sc,cb*ca*sc-sb*sa*cc,cb*ca*cc+sb*sa*sc]
for i,(name,parent,x,y,z) in enumerate(joints):
 node=dict(name=name,translation=[x,y,-z],rotation=q(*pose(i,0)[1]),mesh=i)
 if parent>=0:g['nodes'][parent].setdefault('children',[]).append(i)
 g['nodes'].append(node)
 g['meshes'].append(dict(name=name,primitives=[]))
g['images']=[dict(name='Tern • airframe',bufferView=view(texture),mimeType='image/png')]
g['textures']=[dict(source=0)]
for name,rgb,m,s,uv in palette:
 linear=[((x/255+.055)/1.055)**2.4 if x>10 else x/3294.6 for x in rgb]
 params=dict(baseColorFactor=linear+[1],metallicFactor=m,roughnessFactor=1-s)
 if uv:params['baseColorTexture']=dict(index=0)
 mat=dict(name=name,doubleSided=True,pbrMetallicRoughness=params)
 if name=='Optical coating':mat.update(emissiveTexture=dict(index=0),emissiveFactor=[.38,.38,.38])
 g['materials'].append(mat)
for j,c,verts,idx in groups:
 v=verts.copy()
 v[:,[2,5]]*=-1
 normal=v[:,3:6];norm=np.linalg.norm(normal,axis=1);normal[norm<.001]=[0,1,0]
 normal/=np.linalg.norm(normal,axis=1,keepdims=True)
 idx=idx.reshape(-1,3)[:,::-1].reshape(-1)
 v[:,7]=1-v[:,7]
 assert idx.max()<len(v) and np.isfinite(v).all()
 att=dict(POSITION=data(v[:,:3]),NORMAL=data(normal))
 if palette[c][4]:att['TEXCOORD_0']=data(v[:,6:],'VEC2')
 g['meshes'][j]['primitives'].append(dict(material=c,attributes=att,indices=data(idx,'SCALAR',True)))
for name,invert in [('Fold',False),('Deploy',True)]:
 anim=dict(name=name,samplers=[],channels=[])
 times=data(np.linspace(0,1,31),'SCALAR')
 for j in (1,2,3,4,7,8):
  frames=[pose(j,1-t if invert else t) for t in np.linspace(0,1,31)]
  def track(path,vals,fmt):
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=j,path=path)))
   anim['samplers'].append(dict(input=times,output=data(vals,fmt),interpolation='LINEAR'))
  track('rotation',[q(*e) for p,e in frames],'VEC4')
  if j in (1,2,3,4):track('translation',[p*[1,1,-1] for p,e in frames],'VEC3')
 g['animations'].append(anim)
g['buffers']=[dict(byteLength=len(buf))]
header=json.dumps(g,separators=(',',':')).encode()
header+=b' '*(-len(header)%4)
out=struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')
out+=header+struct.pack('<I4s',len(buf),b'BIN\0')+buf
assert len(out)==struct.unpack_from('<I',out,8)[0]
Path('Tern.glb').write_bytes(out)
print('GLB',len(out),'bytes')

