from pathlib import Path
import pickle,numpy as np
m=np.load('Body.npz');v,f=m['v'],m['q']
r=pickle.load(open('../components/Assembly.dat','rb'));r[0]=(r[0][0],'Shell',v,f,True,'')
pickle.dump(r,open('Assembly.dat','wb'),protocol=4)
