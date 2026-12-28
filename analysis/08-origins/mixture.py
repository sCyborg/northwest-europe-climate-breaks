from regions import *
import time
from analyze import groups,periods,horizons
def aggregate(y):
 a,b=endpoints(y)
 timeaxis=np.arange(str(y)+('-12-01' if y==1960 else '-01-01'),str(y+1)+'-01-01',dtype='datetime64[D]')
 mos=timeaxis.astype('datetime64[M]').astype(int)%12
 x,lat,p,t,g,h,l=np.moveaxis(b,-1,0);temp=a[...,1,None]
 k=classify(x,lat)
 v=np.broadcast_arrays(np.ones_like(p),t-273.15,p,temp-t,(temp-t*(a[...,0,None]/p)**.2854),l)
 # sums, over sites and days within month
 result=[]
 for group in ['NL','Europe']:
  m=groups[group]
  w=(k[:, :,m,:]+12*(np.arange(4)[None,None,None,:]+4*(np.arange(2)[None,:,None,None]+2*mos[:,None,None,None]))).ravel()
  result.append(np.stack([np.bincount(w,v0[:,:,m,:].ravel(),minlength=12*2*4*12).reshape(12,2,4,12)[np.unique(mos)] for v0 in v],axis=-1))
 np.save(f'mix/{y}.npy',np.stack(result))
def report():
 m=np.concatenate([np.load(f'mix/{y}.npy') for y in range(1960,2026)],axis=1)
 rows=[];effects=[]
 for season,start,n in zip(periods,[1,0,3,6,9],[12,3,3,3,3]):
  j=ix[:,None]*12+start+np.arange(n)
  u=m[:,j].sum(2)
  for g,name in enumerate(['NL','Europe']):
   for l,level in enumerate([925,850]):
    for k,h in enumerate(horizons):
     z=u[g,:,l,k]
     for year in [1988,1999,2014]:
      split=year-1961
      a,b=[q.sum(0) for q in (z[split-10:split],z[split:split+10])]
      pa=a[:,0]/a[:,0].sum();pb=b[:,0]/b[:,0].sum()
      def avg(q):return np.divide(q[:,1:],q[:,0,None],out=np.full_like(q[:,1:],np.nan),where=q[:,0,None]>0)
      va,vb=avg(a),avg(b)
      for ii,r in enumerate(names):
       rows.append([name,season,level,h,year,r,int(a[ii,0]),int(b[ii,0]),pa[ii],pb[ii],*va[ii],*vb[ii]])
      ta,tb=va[:,0],vb[:,0]
      good=(a[:,0]>0)&(b[:,0]>0)
      # For rare categories absent on one side hold within-region temperature fixed at the observed mean.
      mix=np.nansum((pb-pa)*np.where(good,(ta+tb)/2,np.where(a[:,0]>0,ta,tb)))
      within=np.nansum((pa+pb)/2*(tb-ta))
      actual=b[:,1].sum()/b[:,0].sum()-a[:,1].sum()/a[:,0].sum()
      assert abs(actual-mix-within)<1e-5
      effects.append([name,season,level,h,year,.5*abs(pa-pb).sum(),actual,mix,within])
 write('source_regions','group season level days boundary region n_before n_after share_before share_after T_before pressure_before change_before remainder_before low_before T_after pressure_after change_after remainder_after low_after',rows)
 write('mix','group season level days boundary total_variation delta_source between_regions within_regions',effects)
if __name__=='__main__':
 Path('mix').mkdir(exist_ok=True)
 todo=set(range(1960,2026))
 while todo:
  for y in sorted(todo):
   if Path(f'mix/{y}.npy').exists():todo.remove(y)
   elif Path(f'endpoints/{y}.npy').exists():
    time.sleep(.2);aggregate(y);todo.remove(y)
  if todo:time.sleep(10)
 report()
