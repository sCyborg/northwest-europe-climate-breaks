from process import *
from regions import classify,angle,endpoints
def check(year,b):
 a=endpoints(year)[1][-len(b):].astype(float);b=b.astype(float)
 out=[]
 ca,cb=[classify(z[...,0],z[...,1]) for z in [a,b]]
 dist=angle(a,b)
 for j,lev in enumerate([925,850]):
  for k,h in enumerate([5,7,14,30]):
   i=np.s_[:,j,:,k]
   freq=lambda c:np.stack([(c[i]==n).mean(0) for n in range(12)])
   mean=lambda z:z[i][...,3].mean(0)
   out.append([year,h,lev,np.median(dist[i]),(ca[i]==cb[i]).mean(),np.abs(freq(ca)-freq(cb)).sum(0).mean()/2,np.mean(np.abs(a[i][...,3]-b[i][...,3])),np.corrcoef(mean(a),mean(b))[0,1],(mean(a)-mean(b)).mean(),np.mean(abs(mean(a)-mean(b)))])
 return out
cols='year days level median_km same_region TV_distance daily_T_MAE station_mean_T_corr daily_minus_six_meanbias station_mean_MAE'
if __name__=='__main__':
 pending=set([1961,1988,1999,2014,2025]);rows=[]
 while pending:
  for y in sorted(pending):
   path=Path(f'endpoints/six{y}.npy')
   if not path.exists() and ready(y,True):process(y,True)
   if path.exists() and Path(f'endpoints/{y}.npy').exists():
    time.sleep(.2)
    rows+=check(y,endpoints('six'+str(y))[1]);pending.remove(y)
    write('validation',cols,rows)
  if pending:time.sleep(10)
