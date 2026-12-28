import os, platform
import numpy as np,ctypes as ct,netCDF4 as nc,csv,time,sys,calendar
from pathlib import Path
fn=ct.CDLL(str(Path(os.environ.get('CLIMATE_NATIVE_LIBRARY', 'follow.dll' if platform.system()=='Windows' else 'libfollow.so')).resolve())).trace
fn.restype=None;fn.argtypes=[ct.c_int]*3+[ct.c_void_p]*11
def array(f):return np.ascontiguousarray(np.load(f+'.npy'))
mask,sst,water,lookup=map(array,['mask','north','allwater','lookup'])
with open('geo.csv') as f:pos=np.array([(r['lon'],r['lat']) for r in csv.DictReader(f)],float)
def go(u,v,lat,pos,mon,sub):
 nt=len(u)-12
 out=np.empty((nt,len(pos),3,9),np.float32)
 paths=np.full(((nt+119)//120,len(pos),12,2),np.nan,np.float32)
 arr=[u,v,lat,pos,mask,mon,sst,water,lookup,out,paths]
 assert [q.dtype.name for q in arr]=='float32 float32 float32 float64 uint8 int32 float32 float32 int32 float32 float32'.split() and all(q.flags.c_contiguous for q in arr)
 fn(nt,len(pos),sub,*[q.ctypes.data for q in arr])
 return out,paths
def load(c,y,sl):
 with nc.Dataset(c+str(y)+'.nc') as ds:
  t=ds['time'];start=nc.num2date(t[0],t.units)
  assert (start.year,start.month,start.day,start.hour)==(y,1,1,0) and np.all(np.diff(t[:])==6) and len(t)==(365+calendar.isleap(y))*4
  a=ds[c+'wnd'][sl]
  assert not np.ma.getmaskarray(a).any() and np.abs(a).max()<105 and np.allclose(ds['lon'][:],np.arange(192)*1.875)
  return np.ascontiguousarray(a,np.float32),np.ascontiguousarray(ds['lat'][:],np.float32)
def process(y,sub=4):
 first='1960-12-01' if y==1960 else f'{y}-01-01'
 times=np.arange(np.datetime64(first,'h')-np.timedelta64(72,'h'),np.datetime64(f'{y+1}-01-01','h'),np.timedelta64(6,'h'))
 mon=(times.astype('datetime64[M]')-np.datetime64('1960-11')).astype(np.int32)
 wind=[]
 for c in 'uv':
  a,lat=load(c,y,slice(-136,None) if y==1960 else slice(None))
  if y>1960:a=np.concatenate([load(c,y-1,slice(-12,None))[0],a])
  assert len(a)==len(times)
  wind.append(a)
 out,paths=go(*wind,lat,pos,mon,sub)
 valid=np.isfinite(out[:,:,0,0]);assert valid.mean()>.999
 assert np.nanmax(out[:,:,:,1]+out[:,:,:,4])<=sub*12
 assert np.nanmax(out[:,:,:,2]-out[:,:,:,4])<=0
 out[:,:,:,[1,2,3,4,6,8]]*=6/sub
 out[:,:,:,[5,7]]*=6/sub
 a=np.concatenate([out,np.broadcast_to(valid[:,:,None,None],out.shape[:-1]+(1,))],axis=3)
 z=np.array([np.nansum(a[mon[12:]==m],0,dtype=np.float64) for m in np.unique(mon[12:])])
 np.savez_compressed(f'calc/{y}-{sub}',sums=z,paths=paths,dates=times[12::120].astype(str),invalid=(~valid).sum())
 print(y,sub,'excluded',(~valid).sum(),flush=True)
if __name__=='__main__':
 Path('calc').mkdir(exist_ok=True)
 if 'check' in sys.argv:
  for y in [1961,1988,1999,2014,2025]:process(y,8)
 else:
  for y in range(1960,2026):
   if Path(f'calc/{y}-4.npz').exists():continue
   while not all(Path(c+str(y)+'.nc').exists() for c in 'uv'):
    if 'wait' not in sys.argv:sys.exit()
    time.sleep(5)
   process(y)
