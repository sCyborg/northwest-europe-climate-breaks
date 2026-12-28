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
seasons=['Annual','Winter','Spring','Summer','Autumn']
with open('physics-monthly.csv') as f:
 r=csv.reader(f);dates=next(r)[1:];series={k:np.array(v,float) for k,*v in r}
days=np.array([calendar.monthrange(*map(int,i.split('-')))[1] for i in dates])
rows=[];values=[];main={}
for k,v in series.items():
 for season,first,length in zip(seasons,[1,0,3,6,9],[12,3,3,3,3]):
  ix=np.arange(65)[:,None]*12+first+np.arange(length)
  y=(days[ix]*v[ix]).sum(1)/days[ix].sum(1)
  values.append([k,season,*y])
  if not np.isfinite(y).all():continue
  for start,h in [(1961,10),(1961,8),(1961,12),(1971,10)]:
   a=y[start-1961:];models=steps(a,h);b,p=models[0];dates0=[i+start for i in p]
   means=[z.mean() for z in np.split(a,p)]
   x=np.arange(len(a))
   def bic(pred,d):return len(a)*np.log(np.mean((a-pred)**2))+d*np.log(len(a))
   trend=min(bic(np.polyval(np.polyfit(x,a,d),x),d+1) for d in [1,2])
   rows.append([k,season,start,h,' '.join(map(str,dates0)),' '.join('%.5g'%m for m in means),round(trend-b,3)])
   if (start,h)==(1961,10):main[k,season]=dates0
write('results','series period start minimum breaks means smooth_BIC_minus_steps_BIC',rows)
write('seasonal','series period '+' '.join(map(str,range(1961,2026))),values)
for k in series:
 print(k,' | '.join(','.join(map(str,main[k,s])) or '-' if (k,s) in main else 'NA' for s in seasons))
with open('temperatures.csv') as f:stations={k:np.array(v,float) for k,*v in csv.reader(f)}
assert len(stations)==162
corr=[]
for k,s,*v in values:
 if not np.isfinite(v).all():continue
 first,length=[(1,12),(0,3),(3,3),(6,3),(9,3)][seasons.index(s)]
 ix=np.arange(65)[:,None]*12+first+np.arange(length)
 for area in ['NL','outside NL']:
  m=np.array([a for sid,a in stations.items() if (len(sid)==3)==(area=='NL')])
  z=(m[:,ix]*days[ix]).sum(2)/days[ix].sum(1)
  a=np.diff(v);b=np.diff(z,axis=1);avg=b.mean(0)
  rr=[np.corrcoef(a,t)[0,1] for t in b]
  corr.append([k,s,area,*[round(r,3) for r in [np.corrcoef(a,avg)[0,1],np.median(rr),np.corrcoef(a[:-1],avg[1:])[0,1],np.corrcoef(a[1:],avg[:-1])[0,1]]]])
write('correlations','series period area r_changes median_station_r physics_leads_1y temperature_leads_1y',corr)
exec(Path('plot.py').read_text(encoding='utf-8-sig'))
