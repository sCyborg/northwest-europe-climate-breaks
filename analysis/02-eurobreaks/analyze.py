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
data=defaultdict(dict);meta={}
with open('monthly.csv',encoding='utf8') as f:
 for src,sid,cc,name,lat,lon,y,m,v in list(csv.reader(f))[1:]:
  if src!='KNMI' and (cc=='NL' or name.startswith('CET_')):continue
  data[src,sid][int(y)*12+int(m)-1]=float(v)
  meta[sid]=(cc,name,lat,lon)
seasons=['Annual','DJF','MAM','JJA','SON']
res=[];groups=defaultdict(dict)
days={i:calendar.monthrange(i//12,i%12+1)[1] for i in range(1900*12,2026*12)}
for (src,sid),a in data.items():
 first=max(i for i in range(1899*12,2026*12) if i not in a)
 for start in [1961,1901,1951,1971]:
  if first>=start*12-1:continue
  t=np.arange(start,2026)
  M=np.array([[a[i] for i in range(y*12-1,y*12+12)] for y in t])
  D=np.array([[days[i] for i in range(y*12-1,y*12+12)] for y in t])
  for season,j in zip(seasons,[slice(1,None),slice(0,3),slice(3,6),slice(6,9),slice(9,12)]):
   v=(M[:,j]*D[:,j]).sum(1)/D[:,j].sum(1)
   for h in ([10,8,12] if start==1961 else [10]):
    b,p=steps(v,h)[0]
    means=[z.mean() for z in np.split(v,p)]
    breaks={int(t[i]):float(delta) for i,delta in zip(p,np.diff(means))}
    groups[src,start,h,season][sid]=breaks
    res.append([src,sid,*meta[sid],start,h,season,' '.join(map(str,breaks)),' '.join('%.3f'%m for m in means)])
write('results','source id country name latitude longitude start minimum season breaks segment_means_C',res)
def counts(g):
 C=Counter(i for b in g.values() for i in b)
 return [len(g),*[sum(any(abs(i-y)<=w for i in b) for b in g.values()) for y in [1988,2014] for w in [0,2]],sum(1988 in b and 2014 in b for b in g.values()),C.most_common(4)]
for src in ['qcf','qcu','KNMI']:
 for season in seasons:
  g=groups[src,1961,10,season]
  print(src,season,counts(g))
  if src=='KNMI':print([(s,list(b)) for s,b in g.items()])
for start,h in [(1901,10),(1951,10),(1971,10),(1961,8),(1961,12)]:
 print(start,h,counts(groups['qcf',start,h,'Annual']))
g=groups['qcf',1961,10,'Annual']
ccs=sorted(set(meta[s][0] for s in g))
for c in ccs:
 sub={s:b for s,b in g.items() if meta[s][0]==c}
 print(c,meta[next(iter(sub))][1],counts(sub)[:6])
for excl in [['NL'],['GM','NL']]:
 print(excl,counts({s:b for s,b in g.items() if meta[s][0] not in excl}))
for y in [1988,2014]:
 print(y,len({meta[s][0] for s,b in g.items() if y in b}),min(b[y] for b in g.values() if y in b))
print('both',len({meta[s][0] for s,b in g.items() if 1988 in b and 2014 in b}))
for src in ['qcf','qcu']:
 print('paired',counts({s:b for s,b in groups[src,1961,10,'Annual'].items() if s in g and s in groups['qcu',1961,10,'Annual']}))
import json
names=dict(zip(ccs,'Austria Belgium Bosnia_and_Herzegovina Belarus Denmark Ireland Estonia Czechia Finland France Germany Croatia Hungary Iceland Latvia Lithuania Slovakia Luxembourg Norway Poland Serbia Romania Russia Slovenia Spain Sweden Switzerland UK Ukraine'.replace('_','_').split()))
rows=[]
for src in ['KNMI','qcf']:
 for sid in groups[src,1961,10,'Annual']:
  cc,name,*_=meta[sid]
  rows.append([names.get(cc,'Netherlands').replace('_',' '),name.replace('_',' ').strip().title(),sid,*[list(groups[src,1961,10,s][sid]) for s in seasons]])
rows.sort()
write('stations','country station id annual winter spring summer autumn',([*r[:3],*[' '.join(map(str,a)) for a in r[3:]]] for r in rows))
Path('explore.html').write_text(Path('template.html').read_text(encoding='utf8').replace('DATA_JSON',json.dumps(rows)),encoding='utf8')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axs=plt.subplots(5,1,figsize=(11,7.6),sharex=True)
fig.subplots_adjust(left=.14,right=.97,top=.84,bottom=.13,hspace=.22)
fig.text(.04,.927,'When did European stations change level?',fontsize=22,weight='bold',color='#173545')
fig.text(.04,.877,'Number of stations selecting each year   /   154 stations outside the Netherlands   /   1961–2025',fontsize=12,color='#426072')
for ax,se,label in zip(axs,seasons,['Annual','Winter','Spring','Summer','Autumn']):
 C=Counter(i for b in groups['qcf',1961,10,se].values() for i in b)
 xx=list(range(1971,2017))
 ax.bar(xx,[C[i] for i in xx],color=['#cb4c19' if i in (1988,2014) else '#147975' for i in xx],width=.83)
 for i in [1988,2014]:ax.axvline(i,color='#cb4c19',alpha=.25,ls=':',zorder=0)
 for i,v in C.most_common(2):
  ax.text(i,v+4,f'{i} ({v})',fontsize=9,ha='center',color='#173545',weight='bold')
 ax.set(ylim=(0,132),xlim=(1970,2017.5),yticks=[],xticks=range(1975,2017,5))
 ax.text(-.025,.35,label,transform=ax.transAxes,ha='right',weight='bold',color='#173545',fontsize=12)
 ax.spines[:].set_visible(False);ax.axhline(0,color='#9fb4b7');ax.tick_params(length=0,pad=6)
fig.text(.04,.038,'NOAA GHCN-M v4 adjusted monthly temperatures   /   Orange marks 1988 and 2014   /   Minimum segment of 10 years',fontsize=10,color='#426072')
fig.savefig('seasons.png',dpi=155)
