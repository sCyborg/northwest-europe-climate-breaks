import numpy as np, calendar,zipfile
from pathlib import Path
years=np.arange(1901,2026)
m=np.array([l.split()[1:] for l in Path('tg_hom_mnd260.txt').read_text(encoding='latin1').splitlines() if l.strip().startswith('260 ') and int(l.split()[1][:4])<=years[-1]],float)
d=np.array([i*10000+j*100+calendar.monthrange(i,j)[1] for i in years for j in range(1,13)])
assert np.array_equal(m[:,0]//100,d//100)
def annual(v):return v.reshape(-1,12).sum(1)
y=annual(m[:,1]*(d%100))/annual(d%100)
z=zipfile.ZipFile('etmgeg_260.zip')
rows=[l.split(',') for l in z.read(z.namelist()[0]).decode('latin1').splitlines() if l.strip().startswith('260,') and int(l.split(',')[1][:4])<=years[-1]]
assert np.array_equal([int(r[1]) for r in rows],[int(str(i).replace('-','')) for i in np.arange('1901-01-01','2026-01-01',dtype='datetime64[D]')])
raw=np.array([int(r[11])/10 for r in rows])
daily=np.add.reduceat(raw,np.r_[0,annual(d%100).cumsum()[:-1]])/annual(d%100)
np.savetxt('annual.csv',np.c_[years,y,daily],fmt='%d,%.6f,%.6f',header='year,KNMI_homogenized_C,KNMI_daily_archive_C',comments='')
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
for v in [y,daily,np.r_[y,11.7]]:
 print(v[-5:])
 for h in [5,8,10,12,15,20]:
  print(h,[(round(float(b),2),[i+1901 for i in p]) for b,p in steps(v,h)[:3]])
n=len(y);x=(years-1960)/10
one=np.ones(n)
def fit(X,k=0,v=y):
 X=np.array(X).T
 c=np.linalg.lstsq(X,v,rcond=None)[0];pred=X@c
 return n*np.log(np.mean((v-pred)**2))+(len(c)+k)*np.log(n),c,pred
idx=range(10,n-9)
line=[one,x];quad=line+[x*x]
def jump(i):return (np.arange(n)>=i)*1.
def bend(i):return np.maximum(x-x[i],0)
for X in [line,quad]:
 print('base',fit(X)[:2])
 for fun in [jump,bend]:
  results=sorted((fit(X+[fun(i)],1)[0],i) for i in idx)
  i=results[0][1]
  print(fun.__name__,[(round(float(b),2),int(years[j])) for b,j in results[:4]],fit(X+[fun(i)],1)[1])
for a in [1,2]:
 p=next(p for b,p in steps(y) if len(p)==a)
 print(p,[v.mean() for v in np.split(y,p)])
pairs=[(i,j) for i in idx for j in idx if j-i>=10]
for X in [line,quad]:
 print('two jumps',min((float(fit(X+[jump(i),jump(j)],2)[0]),int(years[i]),int(years[j])) for i,j in pairs))
k=min(idx,key=lambda i:fit(line+[bend(i)],1)[0])
_,c,trend=fit(line+[bend(k)],1)
p=steps(y)[0][1]
_,_,stairs=fit([one]+[jump(i) for i in p],len(p))
# Reselect all locations for each simulation. Compare best two-step and continuous hinge RSS.
basis=np.array([np.linalg.qr(np.array(line+[bend(i)]).T)[0] for i in idx])
A,B=np.array(pairs).T
def ratio(Y):
 S=np.c_[np.zeros(len(Y)),Y.cumsum(1)]
 total=(Y**2).sum(1)
 sr=total-(S[:,A]**2/A+(S[:,B]-S[:,A])**2/(B-A)+(S[:,[-1]]-S[:,B])**2/(n-B)).max(1)
 hr=total-((Y@basis.transpose(1,0,2).reshape(n,-1)).reshape(len(Y),-1,3)**2).sum(2).max(1)
 return n*np.log(hr/sr)-np.log(n)
rng=np.random.default_rng(576)
obs=ratio(y[None,:])[0]
print('observed',obs,'lag1',np.corrcoef((y-trend)[1:],(y-trend)[:-1])[0,1])
for size in [1,5]:
 def sim():
  ids=(rng.integers(n,size=(100,n//size,1))+np.arange(size))%n
  return ratio(trend+(y-trend)[ids.reshape(100,n)])
 print(size,np.mean(np.concatenate([sim() for _ in range(100)])>=obs))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(11,5.3))
fig.subplots_adjust(left=.075,right=.975,bottom=.2,top=.79)
fig.text(.075,.90,'De Bilt   /   Two ways to fit 125 years of warming',fontsize=19,weight='bold',color='#162d42')
fig.text(.075,.835,'Annual mean temperature (\u00b0C)     |     KNMI homogenized series, 1901-2025',fontsize=11,color='#496171')
ax.plot(years,y,'o-',lw=1,ms=3,color='#94a6b5',label='Annual mean')
ax.step(years,stairs,where='mid',lw=2.6,color='#c44820',label='Two level changes')
ax.plot(years,trend,color='#00677a',lw=2.6,label='Continuous warming')
for i in p:
 ax.axvline(years[i]-.5,ls=':',color='#c44820',alpha=.6)
 ax.text(years[i]-.5,7.53,str(years[i]),ha='center',color='#b03712',weight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=2))
ax.set(ylim=(7.3,12.2),xlim=(1900,2026),xticks=[1901,1920,1940,1960,1980,2000,2025])
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=8,colors='#405465')
ax.grid(axis='y',alpha=.25);ax.set_axisbelow(True)
ax.legend(frameon=False,loc='upper left',ncol=3,fontsize=10)
fig.text(.075,.055,'Source: Royal Netherlands Meteorological Institute (KNMI)   |   Day-weighted monthly means   |   Minimum segment 10 years',fontsize=9,color='#496171')
plt.savefig('DeBilt.png',dpi=165)
