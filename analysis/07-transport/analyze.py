import numpy as np, calendar,zipfile,csv
from pathlib import Path
from collections import Counter,defaultdict
def write(name,header,rows):
 with open(name+'.csv','w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def steps(v,h=10):
 n=len(v)
 s=np.r_[0,v.cumsum()]
 q=np.r_[0,(v*v).cumsum()]
 a,b=np.indices((n+1,n+1))
 cost=np.where(b-a>=h,q[b]-q[a]-(s[b]-s[a])**2/np.maximum(b-a,1),np.inf)
 f=np.full(n+1,np.inf);f[0]=0
 prev=[];models=[]
 for k in range(1,n//h+1):
  scores=f[:,None]+cost
  prev.append(scores.argmin(0));f=scores.min(0)
  p=[n]
  for r in prev[::-1]:p.insert(0,int(r[p[0]]))
  models.append((n*np.log(f[n]/n)+(2*k-1)*np.log(n),p[1:-1]))
 return sorted(models)
import json
def load(p):
 with open(p+'.csv',encoding='utf8') as f:return list(csv.DictReader(f))
st=load('stations');geo=load('geo')
assert [r['id'] for r in st]==[r['id'] for r in geo] and len(st)==162
d,atl,coast,lat,lon,elev,X,Y=[np.array([float(r[k]) for r in geo]) for k in 'north_km atlantic_km coast_km lat lon elevation X Y'.split()]
countries=np.array([r['country'] for r in st])
assert np.all(d>=coast-2) and np.all(elev>-900)
with open('temperatures.csv') as f:T={k:np.array(v,float) for k,*v in csv.reader(f)}
with open('features.csv') as f:features=list(csv.reader(f))[1:]
years=np.arange(1961,2026);ix=np.arange(65)
days=np.array([calendar.monthrange(i//12,i%12+1)[1] for i in range(1960*12+11,2026*12)])
folds=[(ix[(ix<j-1)|(ix>j+5)],ix[j:j+5]) for j in range(0,65,5)]
def ratio(a,b):return np.divide(a,b,out=np.full_like(a,np.nan),where=b!=0)
def metrics(M):
 hit,ns,land,final,allland,temps,age,at,valid,n=np.moveaxis(M,-1,0)
 return np.stack([100*hit/n,ratio(ns,hit),ratio(land,hit),final/n,allland/n,ratio(temps,ns),ratio(age,hit),ratio(at,valid),ns/n,hit,n],-1)
cols='hit_pct NS_hours_if_hit land_since_NS_h final_land_h all_land_h NS_SST_C age_since_NS_h route_SST_C NS_h_per_arrival hits arrivals'
def reg(z,y,train,test,pen):
 a=z[train];m=a.mean(0);sd=a.std(0);sd[sd<1.e-8]=1
 a=(a-m)/sd
 mu=y[train].mean(0)
 return mu+(z[test]-m)/sd@np.linalg.solve(a.T@a+np.diag(pen),a.T@(y[train]-mu))
def rm(a,b):return np.sqrt(((a-b)**2).mean(0))
def r2(a,b):return 1-rm(a,b)**2/a.var(0)
def cuts(x):
 if x.std()<1e-8:return ''
 return ' '.join(map(str,years[steps(x)[0][1]]))
def pooled(y,base,dyn):
 # station anomalies, station calibration through 1985. Spatial leave-one-country-out + future years
 target=y-y[:25].mean(0)
 attrs=np.column_stack([lat,lon,elev,coast])
 attrs=(attrs-attrs.mean(0))/attrs.std(0)
 z=(base-base[:25].mean(0))/base[:25].std(0)
 core=np.concatenate([np.broadcast_to(z[:,None,:],(len(years),162,4)),(z[:,None,:,None]*attrs[None,:,None,:]).reshape(len(years),162,-1)],2)
 def fit(col):
  mat=np.concatenate([core,z[:,:,None].transpose(0,2,1)*col[None,:,None]],2)
  pred=np.zeros_like(target[25:])
  for country in np.unique(countries):
   test=countries==country
   a=mat[:25,~test].reshape(-1,mat.shape[2]);v=target[:25,~test].ravel()
   pred[:,test]=mat[25:,test]@np.linalg.solve(a.T@a+50*np.eye(a.shape[1]),a.T@v)
  return pred
 out=[]
 for c in [np.log1p(d/100),dyn[:25].mean(0)]:
  out.append(fit((c-c.mean())/c.std()))
 return [rm(target[25:],p) for p in out]
def one(s,start,n):
 j=ix[:,None]*12+start+np.arange(n)
 y=np.column_stack([(days[j]*T[r['id']][j]).sum(1)/days[j].sum(1) for r in st])
 f={r[1]:np.array(r[2:],float) for r in features if r[0]==s}
 u,v,sea=[f[k] for k in ['uwnd NW Europe','vwnd NW Europe','sst North Sea']]
 base=np.c_[u,v,sea,ix]
 A=S[j].sum(1);m=metrics(A)
 a=m[:,:,2];cl=metrics(A.sum(0))
 # Time integrated SST deviation from early-period North Sea climatology for each arrival month
 z=S[:,: ,2,:]
 ref=np.array([z[1+k:301:12,:,5].sum()/z[1+k:301:12,:,1].sum() for k in range(12)])
 thermal=((z[:,:,5]-z[:,:,1]*ref[(np.arange(len(z))-1)%12,None])[j].sum(1)/A[:,:,2,9])/72
 sp=pooled(y,base,a[:,:,0])
 # Include full dynamic paths with distance-geography interactions
 def dynamic():
  cols0=[a[:,:,0],a[:,:,8],thermal]
  cols1=[a[:,:,3],(A[:,:,2,7]-A[:,:,2,8]*10)/72/A[:,:,2,9]]
  return [np.stack(c,axis=2) for c in [cols0,cols0+cols1]]
 dyn=dynamic()
 def cv(z):
  return np.concatenate([reg(z,y,train,test,[5,5,5,0]) for train,test in folds])
 baseline=cv(base)
 perf=[];err=[]
 for xx in dyn:
  pred=np.empty_like(y);future=np.empty_like(y[25:])
  for i in range(162):
   b=np.c_[base,xx[:,i]];pen=[5,5,5,0]+[5]*xx.shape[2]
   pred[:,i]=np.concatenate([reg(b,y[:,i],train,test,pen) for train,test in folds])
   future[:,i]=reg(b,y[:,i],ix[:25],ix[25:],pen)
  perf.extend([r2(y,pred),rm(y[25:],future)]);err.append(y-pred)
 frozen=reg(base,y,ix[:25],ix[25:],[5,5,5,0])
 vals=np.stack([*sp,r2(y,baseline),*perf,rm(y[25:],frozen)],axis=1)
 for i,r in enumerate(st):
  raw=cuts(y[:,i]);assert raw==r[s.lower()]
  bs=[cuts(a[:,i,k]) for k in [0,8,3]]+[cuts(thermal[:,i]),cuts(err[0][:,i])]
  records.append([r['id'],r['country'],r['station'],s,d[i],*cl[i,2],*vals[i],raw,*bs])
  for w,h in enumerate([24,48,72]):
   sensitivity.append([r['id'],s,h,*cl[i,w],cuts(m[:,i,w,0]),cuts(m[:,i,w,8])])
  history.extend([r['id'],s,yr,*a[t,i],thermal[t,i],y[t,i],baseline[t,i],y[t,i]-err[0][t,i],y[t,i]-err[1][t,i]] for t,yr in enumerate(years))
 print(s,'pooled RMSE',np.sqrt(np.mean(vals[:,:2]**2,axis=0)), 'exposure better',sum(vals[:,1]<vals[:,0]),'med R2',np.median(vals[:,[2,3,5]],0),'median gain',np.median(vals[:,3]-vals[:,2]),'better',sum(vals[:,3]>vals[:,2]),'future RMSE',np.sqrt(np.mean(vals[:,[7,4,6]]**2,axis=0)))
if __name__=='__main__':
 S=np.load('monthly.npy');assert S.shape==(781,162,3,10)
 records=[];history=[];sensitivity=[]
 for s,j,n in zip(['Annual','Winter','Spring','Summer','Autumn'],[1,0,3,6,9],[12,3,3,3,3]):one(s,j,n)
 write('station_results','id country station season north_km '+cols+' space_distance_rmse space_hit_rmse base_r2 ns_r2 ns_frozen_rmse all_r2 all_frozen_rmse base_frozen_rmse air_breaks hit_breaks hours_breaks final_land_breaks thermal_breaks residual_breaks',records)
 write('seasonal_history','id season year '+cols+' thermal observed base ns all_paths',history)
 write('sensitivity','id season horizon '+cols+' hit_breaks hours_breaks',sensitivity)
