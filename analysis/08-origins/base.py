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
