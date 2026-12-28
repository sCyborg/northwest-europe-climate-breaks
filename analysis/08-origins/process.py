import os, platform
from base import *
import ctypes as ct,netCDF4 as nc,sys,time
run=ct.CDLL(str(Path(os.environ.get('CLIMATE_NATIVE_LIBRARY', 'trace.dll' if platform.system()=='Windows' else 'libtrace.so')).resolve())).run
run.argtypes=[ct.c_int]*4+[ct.c_void_p]*4;run.restype=None
position=np.ascontiguousarray(np.array([[x,y,p] for p in [.925,.85] for x,y in zip(lon,lat)],float))
levels=np.array([1000,925,850,700,600,500,400,300,250,200,150,100])
fields=['uwnd','vwnd','omega','air','pres.sfc']
Path('endpoints').mkdir(exist_ok=True)
def source(y,v,six=False):return Path(('six.' if six else '')+v+'.'+str(y)+'.nc')
def ready(y,six=False):return all(source(yr,v,six).exists() for yr in ([y] if y==1960 or six else [y-1,y]) for v in fields)
def read(y,six=False):
 ticks=4 if six else 1
 ix0=335 if y==1960 else 30 if six else 0
 nd=365+calendar.isleap(y)-ix0
 f=np.empty(((nd+30)*ticks,73,144,12,4),np.float32)
 sp=np.empty(f.shape[:3],np.float32)
 for j,v in enumerate(fields):
  for yr,sl,dst in ([(y,slice((ix0-30)*ticks,None),slice(None))] if ix0 else [(y-1,slice(-30,None),slice(0,30)),(y,slice(None),slice(30,None))]):
   with nc.Dataset(source(yr,v,six)) as d:
    t=d['time'];start=nc.num2date(t[0],t.units)
    assert (start.year,start.month,start.day,start.hour)==(yr,1,1,0) and np.all(np.diff(t[:])==24/ticks) and len(t)==(365+calendar.isleap(yr))*ticks
    assert np.allclose(d['lat'][:],90-np.arange(73)*2.5) and np.allclose(d['lon'][:],np.arange(144)*2.5)
    if j<4:
     assert np.array_equal(d['level'][:12],levels)
     q=d[v][sl,:12]
     assert not np.ma.getmaskarray(q).any() and np.nanmax(abs(q))<500
     f[dst,:,:,:,j]=q.data.transpose(0,2,3,1)
    else:
     a=d['pres'][sl];assert a.min()>35000 and a.max()<115000
     sp[dst]=a.data/100
 assert np.isfinite(f).all() and f[:,:,:,:,3].min()>120
 return f,sp,nd,ticks
def solve(f,sp,nd,ticks,sub):
 out=np.full((nd,len(position),30),np.nan,np.float32)
 for i in range(0,nd,15):
  run(min(15,nd-i),len(position),ticks,sub,f[i*ticks:].ctypes.data,sp[i*ticks:].ctypes.data,position.ctypes.data,out[i:].ctypes.data)
 assert np.isfinite(out).all()
 assert out[:,:,4::7].min()>=100 and out[:,:,4::7].max()<=1000
 return out.reshape(nd,2,162,30)
def process(y,six=False):
 t=time.time()
 f,sp,n,k=read(y,six)
 a=solve(f,sp,n,k,8//k)
 np.save('endpoints/'+('six' if six else '')+str(y),a)
 print(y,six,a.shape,a[...,3].mean(),a[...,24].mean(),time.time()-t,flush=True)
if __name__=='__main__':
 if 'six' in sys.argv:process(1961,True)
 else:
  pending=set(range(1960,2026))
  while pending:
   for y in sorted(pending):
    if Path('endpoints/'+str(y)+'.npy').exists():pending.remove(y)
    elif ready(y):
     process(y);pending.remove(y)
   if 'wait' not in sys.argv:break
   if pending:time.sleep(8)
