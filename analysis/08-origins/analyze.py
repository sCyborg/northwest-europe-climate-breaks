from base import *
periods=['Annual','Winter','Spring','Summer','Autumn']
regions=['Arctic_Greenland','Labrador_W_Atlantic','Subtropical_Azores','NE_Atlantic','Scandinavia_Baltic','Eastern_Europe','Mediterranean_S_Europe','North_Sea','W_Central_Europe','N_America','Eurasia','Other']
names=['arrival_C','source_C','source_normal_C','source_anomaly_C','change_C','dry_C','remainder_C','source_pressure','latitude','low_fraction','ground_fraction','top_fraction','arrival_pressure','arrival_theta','source_theta','theta_change']+regions
horizons=[5,7,14,30]
groups={'NL':countries=='Netherlands','Europe':d>=0,'outside_NL':countries!='Netherlands','near':d<500,'far':d>=500}
def series():
 M=np.concatenate([np.load(f'stats/{y}.npy') for y in range(1960,2026)]).astype(float)
 assert M.shape==(781,2,162,4,len(names)) and np.isfinite(M).all()
 assert np.allclose(M[...,16:].sum(-1),1)
 assert np.max(abs(M[...,0]-M[...,1]-M[...,4]))<1e-4
 for s,start,n in zip(periods,[1,0,3,6,9],[12,3,3,3,3]):
  j=ix[:,None]*12+start+np.arange(n)
  air=np.column_stack([(days[j]*T[r['id']][j]).sum(1)/days[j].sum(1) for r in st])
  a=np.einsum('ij,ijklmv->iklmv',days[j]/days[j].sum(1,keepdims=True),M[j])
  yield s,a,air
def breaks(v):
 if v.std()<1e-8:return ''
 return ' '.join(map(str,years[steps(v)[0][1]]))
def scan(a):
 # multiple breaks for each column independently, solved in batches
 y=a.reshape(65,-1).T
 x=np.arange(66);n=x[None,:]-x[:,None];valid=n>=10
 allcuts=[]
 for start in range(0,len(y),256):
  v=y[start:start+256];v=v-v.mean(1,keepdims=True);b=len(v)
  z=np.pad(v.cumsum(axis=1),((0,0),(1,0)));scores=(z[:,None,:]-z[:,:,None])**2/np.maximum(n,1)
  scores[:,~valid]=-np.inf
  f=scores[:,0,:];levels=[f[:,-1]];prev=[]
  for k in range(2,7):
   idx=slice((k-1)*10,56)
   a0=scores[:,idx,k*10:]+f[:,idx,None]
   ptr=np.argmax(a0,axis=1)
   f=np.full((b,66),-np.inf)
   f[:,k*10:]=np.take_along_axis(a0,ptr[:,None,:],axis=1)[:,0]
   levels.append(f[:,-1]);prev.append(ptr+(k-1)*10)
  rss=(v*v).sum(1)[:,None]-np.stack(levels,axis=1)
  best=(65*np.log(np.maximum(rss/65,1e-14))+(2*np.arange(6)+1)*np.log(65)).argmin(1)
  for i,q in enumerate(best):
   t=65;dates=[]
   for k in range(q+1,1,-1):
    t=prev[k-2][i,t-k*10];dates.append(str(1961+t))
   allcuts.append(' '.join(dates[::-1]))
 return np.array(allcuts,dtype=object).reshape(a.shape[1:])
def route_score(a):
 # proportions change, Euclidean norm of multivariate CUSUM
 v=a-a.mean(-2,keepdims=True);n=np.arange(10,56)
 return (v.cumsum(-2)[...,n-1,:]**2).sum(-1)*65/(n*(65-n))
if __name__=='__main__':
 station=[];record=[];europe=[];deltas=[];aligned=[];profiles=[];R=[]
 focus=[('Annual',1988),('Winter',1988),('Spring',1988),('Autumn',1999),('Annual',2014)]
 for s,a,air in series():
  print(s,flush=True)
  c=scan(a)
  for i,r in enumerate(st):assert breaks(air[:,i])==r[s.lower()]
  for j,lev in enumerate([925,850]):
   for k,h in enumerate(horizons):
    z=a[:,j,:,k];b=c[j,:,k];p=route_score(z.transpose(1,0,2)[:,:,16:]).argmax(1)+1971
    for i,r in enumerate(st):
     station.append([r['id'],r['country'],r['station'],s,lev,h,*z[:,i].mean(0)])
     record.append([r['id'],s,lev,h,r[s.lower()],p[i],*b[i]])
    for g,mask in groups.items():
     u=z[:,mask].mean(1);m=air[:,mask].mean(1);pr=route_score(u[:,16:]);yr=1971+pr.argmax()
     profiles.append([s,lev,h,g,yr,breaks(m),*[breaks(v) for v in u.T]])
     europe.extend([s,lev,h,g,year,x,*vv] for year,x,vv in zip(years,m,u))
     if g in ('NL','Europe'):R.append((s,lev,h,g,u))
     for ss,yr0 in focus:
      if s!=ss:continue
      i=yr0-1961
      both=np.c_[m,u]
      diff=both[i:i+10].mean(0)-both[i-10:i].mean(0)
      deltas.append([s,lev,h,g,yr0,*diff])
    for ss,yr0 in focus:
     if s!=ss:continue
     hit=np.array([str(yr0) in r[s.lower()].split() for r in st])
     for name,v in [('origin_peak',p==yr0)]+[(name,np.array([str(yr0) in dd.split() for dd in b[:,i]])) for i,name in enumerate(names)]:
      aligned.append([s,lev,h,yr0,name,sum(hit),sum(v),sum(v&hit)])
  np.savez_compressed(s+'.npz',values=a.astype('f'),observed=air)
 fields=' '.join(names)
 write('station_means','id country station season level days '+fields,station)
 write('station_breaks','id season level days observed origin_peak '+fields,record)
 write('regional_history','season level days group year observed '+fields,europe)
 write('regional_breaks','season level days group origin_peak observed '+fields,profiles)
 write('decade_differences','season level days group boundary observed '+fields,deltas)
 write('overlap','season level days boundary metric observed_count metric_count overlap',aligned)
 rng=np.random.default_rng(9916)
 # Shuffle the same 13 five-year blocks across all 80 searches. Adjust over dates and comparisons.
 perm=np.array([(rng.permutation(13)[:,None]*5+np.arange(5)).ravel() for _ in range(1999)])
 def tests(scope):
  scores=[];out=[]
  for s,l,h,g,u in R:
   data=u[:,16:] if scope=='origins' else u[:,[names.index(scope)]]
   raw=route_score(data);q=route_score(data[perm]).max(1)
   z=np.r_[raw.max(),q];scores.append(z/z.mean())
   out.append([s,l,h,g,scope,raw.argmax()+1971,(1+sum(q>=raw.max()-1.e-10))/2000])
  top=np.max(scores,0)
  return [r+[np.mean(top>=v[0]-1.e-10)] for r,v in zip(out,scores)]
 write('search_tests','season level days group metric strongest p_dates p_family',[row for f in ['origins','source_C','source_anomaly_C','source_theta','theta_change','remainder_C'] for row in tests(f)])
