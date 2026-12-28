from regions import *
from analyze import periods,breaks
import netCDF4 as nc,time
def build():
 x,y=np.meshgrid(np.arange(-180,180,2.5),90-np.arange(73)*2.5)
 c=classify(x,y)
 keep=(y>0)&(c<7)
 data=[]
 for i in range(1960,2026):
  while not all(Path(f'{v}.{i}.nc').exists() for v in ['air','pres.sfc']):time.sleep(5)
  with nc.Dataset(f'pres.sfc.{i}.nc') as ds:keep &= np.roll(ds['pres'][:].min(0),72,1)>85000
  with nc.Dataset(f'air.{i}.nc') as ds:
   assert ds['level'][2]==850
   a=np.roll(ds['air'][:,2].data,72,2)
   mo=np.array([t.month for t in nc.num2date(ds['time'][:],ds['time'].units)])
   data.extend([a[mo==j].mean(0,dtype=float)-273.15 for j in range(12 if i==1960 else 1,13)])
 w=np.stack([np.cos(np.radians(y))*keep*(c==j) for j in range(7)])
 z=np.einsum('tij,kij->tk',np.array(data),w)/w.sum((1,2))
 np.savez('fixed.npz',z=z,count=(w>0).sum((1,2)))
if __name__=='__main__':
 if not Path('fixed.npz').exists():build()
 v=np.load('fixed.npz');z=v['z'];rows=[];res=[]
 for season,start,n in zip(periods,[1,0,3,6,9],[12,3,3,3,3]):
  j=ix[:,None]*12+start+np.arange(n)
  u=(z[j]*days[j,None]).sum(1)/days[j].sum(1)[:,None]
  rows.extend([season,t,*q] for t,q in zip(years,u))
  for r,q in enumerate(u.T):
   res.append([season,names[r],v['count'][r],breaks(q),*[q[i:i+10].mean()-q[i-10:i].mean() for i in [27,38,53]]])
 write('fixed_history','season year '+' '.join(names[:7]),rows)
 write('fixed_breaks','season region cells breaks delta1988 delta1999 delta2014',res)
