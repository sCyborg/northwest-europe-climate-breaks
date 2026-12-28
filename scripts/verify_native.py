"""Data-free native numerical smoke tests; no raw climate inputs required."""
import ctypes as ct, platform
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def native(name):
 system=platform.system()
 file=name+'.dll' if system=='Windows' else 'lib'+name+('.dylib' if system=='Darwin' else '.so')
 return ct.CDLL(str(ROOT/'.cache'/'native'/file))
def verify_follow():
 fn=native('follow').trace;fn.argtypes=[ct.c_int]*3+[ct.c_void_p]*11;fn.restype=None
 u=np.zeros((13,94,192),np.float32)
 v=u.copy()
 lat=np.linspace(88.542,-88.542,94,dtype=np.float32)
 p=np.array([[3.,56.],[12.,51.]],dtype=np.float64)
 mask=np.ones((3600,14400),np.uint8)
 mon=np.zeros(13,np.int32);sst=np.zeros((1,16500),np.float32);ocean=np.zeros((1,8100),np.float32);lookup=np.full((360,1440),-1,np.int32)
 out=np.zeros((1,2,3,9),np.float32);paths=np.zeros((1,2,12,2),np.float32)
 def call():
  a=[u,v,lat,p,mask,mon,sst,ocean,lookup,out,paths]
  assert all(q.flags.c_contiguous for q in a)
  fn(1,2,4,*[q.ctypes.data for q in a])
 call()
 assert np.allclose(paths[0,:,-1],p) and np.all(out[0,:,2,4]==48)
 u.fill(5);call()
 assert np.allclose(paths[0,:,-1,0],p[:,0]-5*72*3600/111195.08/np.cos(np.deg2rad(p[:,1])),atol=1e-5)
 u.fill(0);v.fill(5);call()
 assert np.allclose(paths[0,:,-1,1],p[:,1]-5*72*3600/111195.08)
 print('follow: stationary, uniform eastward, uniform northward passed')
def verify_trace():
 run=native('trace').run;run.argtypes=[ct.c_int]*4+[ct.c_void_p]*4;run.restype=None
 pos=np.array([[179.,0,.925],[-179.,50,.85],[0.,0.,.85]])
 f=np.zeros((31,73,144,12,4),np.float32);sp=np.full((31,73,144),1000.,np.float32)
 out=np.zeros((1,3,30),np.float32);f[...,3]=280
 def call():
  run(1,3,1,8,f.ctypes.data,sp.ctypes.data,pos.ctypes.data,out.ctypes.data)
  return out.reshape(3,-1)[:,2:].reshape(3,4,7)
 a=call()
 assert np.allclose(a[...,:2],pos[:,None,:2]) and np.allclose(a[...,2],pos[:,None,2]*1000)
 f[...,2]=.01;a=call();days=np.array([5,7,14,30])
 assert np.allclose(a[...,2],pos[:,None,2]*1000-8.64*days)
 f[...,2]=0;f[...,0]=-10;a=call()
 expect=(pos[[0,2],0,None]+np.degrees(10*days*86400/6371000)+180)%360-180
 assert np.max(abs(a[[0,2],:,0]-expect))<.2
 f[...,0]=0;f[...,2]=-.02;a=call()
 assert (a[:,-1,2]==995).all() and (a[:,-1,4]>0).all()
 print('trace: stationary, pressure sign, equatorial date-line, terrain bound passed')
if __name__=='__main__':verify_follow();verify_trace()
