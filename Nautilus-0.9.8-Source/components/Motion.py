"""Kinematics in aircraft space. All three shock assemblies point down at rest."""
import numpy as np
stations={'F':(0.,3.12,.247,.935,-1.045,.189,-.45,3.69,1.059,.23),'L':(-1.59,-1.082,.259,.927,-1.253,0.,-.564,-1.548,.82,.34),'R':(1.59,-1.082,.259,.927,-1.253,0.,-.564,-1.548,.82,.34)}
def joint(zone):
 x,z,w,l,y,k,h,a,length,r=stations[zone[0]]
 if zone[1]=='D':
  s=1 if zone[2]=='R' else -1
  return np.array([x+s*(w-.023),y-.003,z]),np.array([0.,k,1.])/np.hypot(1,k),s*87.
 return np.array([x,h,a]),np.array([1.,0,0]),90. if zone[0]=='F' else -90.
def travel(zone,t):
 return min(1,max(0,t*3.6)) if zone[1]=='D' else min(1,max(0,(1-t)/.71))
def rotation(axis,d):
 x,y,z=axis;t=np.deg2rad(d);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
 return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*(K@K)
