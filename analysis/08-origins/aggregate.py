from regions import *
import netCDF4 as nc,time
lev=np.array([1000,925,850,700,600,500,400,300,250,200,150,100])
def annual_norm(y):
 with nc.Dataset(f'air.{y}.nc') as ds:
  t=ds['time'];mo=np.array([d.month for d in nc.num2date(t[:],t.units)])
  a=ds['air'][:,:12].data
  return np.stack([a[mo==i].mean(0,dtype=float) for i in range(1,13)])
def norm():
 out=Path('climate.npy')
 if out.exists():return np.load(out)
 a=np.zeros((12,12,73,144))
 for year in range(1961,1991):
  while not Path(f'air.{year}.nc').exists():time.sleep(10)
  a+=annual_norm(year)/30
 np.save(out,a.astype('f'))
 return np.load(out)
def interp(clim,x,y,p,m):
 i=np.minimum(71,((90-y)*.4).astype(int));j=((x%360)*.4).astype(int)%144
 k=np.clip(np.searchsorted(-lev,-p,side='right')-1,0,10)
 dy=(90-y)*.4-i;dx=(x%360)*.4-j;dz=(lev[k]-p)/(lev[k]-lev[k+1])
 r=np.zeros(x.shape)
 for h in range(2):
  for t in range(2):
   for u in range(2):
    r+=clim[m,k+h,i+t,(j+u)%144]*(dz if h else 1-dz)*(dy if t else 1-dy)*(dx if u else 1-dx)
 return r
fields=['arrival_C','source_C','source_normal_C','source_anomaly_C','change_C','dry_C','remainder_C','source_pressure','latitude','low_fraction','ground_fraction','top_fraction','arrival_pressure','arrival_theta','source_theta','theta_change']+names
def month(y,clim):
 at,src=endpoints(y)
 timeaxis=np.arange(str(y)+('-12-01' if y==1960 else '-01-01'),str(y+1)+'-01-01',dtype='datetime64[D]')
 assert len(timeaxis)==len(at)
 mos=timeaxis.astype('datetime64[M]').astype(int)%12
 t0,p0=at[...,1,None].astype(float),at[...,0,None].astype(float)
 x,b,p,t,gr,top,low=np.moveaxis(src.astype(float),-1,0)
 reg=classify(x,b)
 dates=(timeaxis[:,None]-np.array([5,7,14,30]).astype('timedelta64[D]'))
 mo=dates.astype('datetime64[M]')
 day=(dates-mo).astype(float)
 length=((mo+1).astype('datetime64[D]')-mo.astype('datetime64[D]')).astype(float)
 phase=mo.astype(int)+(day+.5)/length-.5
 i=np.floor(phase).astype(int);alpha=(phase-i)[:,None,None,:]
 tn=interp(clim,x,b,p,(i%12)[:,None,None,:])*(1-alpha)+interp(clim,x,b,p,((i+1)%12)[:,None,None,:])*alpha
 dry=t*((p0/p)**.2854-1)
 theta0=t0*(1000/p0)**.2854;theta=t*(1000/p)**.2854
 cols=[t0-273.15,t-273.15,tn-273.15,t-tn,t0-t,dry,t0-t-dry,p,b,low,gr,top,p0,theta0,theta,theta0-theta]+[reg==j for j in range(len(names))]
 out=np.stack([np.broadcast_to(z,t.shape) for z in cols],-1)
 assert np.allclose(out[...,0],out[...,2]+out[...,3]+out[...,5]+out[...,6])
 Path('stats').mkdir(exist_ok=True)
 np.save(f'stats/{y}.npy',np.stack([out[mos==m].mean(0) for m in np.unique(mos)]).astype('f'))
if __name__=='__main__':
 c=norm()
 todo=set(range(1960,2026))
 while todo:
  for y in sorted(todo):
   if Path(f'stats/{y}.npy').exists():todo.remove(y)
   elif Path(f'endpoints/{y}.npy').exists():
    time.sleep(.25);month(y,c);todo.remove(y)
  if todo:time.sleep(6)
