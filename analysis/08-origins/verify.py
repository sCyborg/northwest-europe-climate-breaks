from process import *
def verify():
 ns=3
 pos=np.array([[179.,0,.925],[-179.,50,.85],[0.,0.,.85]])
 f=np.zeros((31,73,144,12,4),np.float32);sp=np.full((31,73,144),1000.,np.float32)
 out=np.zeros((1,ns,30),np.float32)
 f[...,3]=280
 def call():
  run(1,ns,1,8,f.ctypes.data,sp.ctypes.data,pos.ctypes.data,out.ctypes.data)
  return out.reshape(ns,-1)[:,2:].reshape(ns,4,7)
 a=call()
 assert np.allclose(a[...,:2],pos[:,None,:2]) and np.allclose(a[...,2],pos[:,None,2]*1000)
 f[...,2]=.01
 a=call()
 days=np.array([5,7,14,30])
 assert np.allclose(a[...,2],pos[:,None,2]*1000-8.64*days)
 f[...,2]=0;f[...,0]=-10
 a=call()
 expect=(pos[[0,2],0,None]+np.degrees(10*days*86400/6371000)+180)%360-180
 assert np.max(abs(a[[0,2],:,0]-expect))<.2
 f[...,0]=0;f[...,2]=-.02
 a=call()
 assert (a[:,-1,2]==995).all() and (a[:,-1,4]>0).all()
 print('Stationary, vertical pressure sign, equatorial date-line and terrain limit passed')
if __name__=='__main__':verify()
