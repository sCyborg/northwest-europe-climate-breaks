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
def fit(x,train,test,pen):
 z=(x-x[train].mean(0))/x[train].std(0)
 a=z[train];mu=y[train].mean(0)
 return mu+z[test]@np.linalg.solve(a.T@a+np.diag(pen),a.T@(y[train]-mu))
def rm(a,b):return np.sqrt(((a-b)**2).mean(0))
def score(a,b):return 1-rm(a,b)**2/a.var(0)
bins=[0,100,250,500,750,1000,1500,5000];band=np.digitize(d,bins)-1
seasons=['Annual','Winter','Spring','Summer','Autumn']
R={};rows=[];details=[];hits={};control={};plus={}
for s,start,n in zip(seasons,[1,0,3,6,9],[12,3,3,3,3]):
 j=ix[:,None]*12+start+np.arange(n)
 y=np.column_stack([(days[j]*T[r['id']][j]).sum(1)/days[j].sum(1) for r in st])
 f={r[1]:np.array(r[2:],float) for r in features if r[0]==s}
 u,v,sea,other,g=[f[k] for k in ['uwnd NW Europe','vwnd NW Europe','sst North Sea','sst NE Atlantic','Global']]
 x=np.c_[u,v,sea]
 q=fit(x,ix[:25],ix[25:],[5]*3)
 wind=fit(x[:,:2],ix[:25],ix[25:],[5]*2)
 A=[]
 for arr,pen in [(x,[5]*3),(np.c_[u,v,ix],[5,5,0]),(np.c_[u,v,ix,sea],[5,5,0,5]),(np.c_[u,v,ix,other],[5,5,0,5]),(np.c_[u,v,ix,other,sea],[5,5,0,5,5])]:
  A.append(np.vstack([fit(arr,a,b,pen) for a,b in folds]))
 a,b,c,h,l=A
 vals=[score(y[25:],q),rm(y[25:],q),score(y[25:],q)-score(y[25:],wind),score(y,a),score(y,c)-score(y,b),score(y,l)-score(y,h),rm(y,b)-rm(y,c)]
 R[s]=np.array(vals)
 breaks=[]
 for i,r in enumerate(st):
  dates=lambda w:' '.join(str(1961+t) for t in steps(w)[0][1])
  raw=dates(y[:,i]);assert raw==r[s.lower()],(s,i,raw,r)
  resid=dates(y[:,i]-a[:,i]);breaks.append(resid)
  rows.append([r['id'],r['country'],r['station'],s,d[i],coast[i],atl[i],lat[i],lon[i],elev[i],*np.array(vals)[:,i],raw,resid])
  for t in ix:details.append([s,r['id'],years[t],y[t,i],q[t-25,i] if t>=25 else '',a[t,i],b[t,i],c[t,i]])
 hits[s]=breaks
 control[s]=[dates(w) for w in (y-b).T];plus[s]=[dates(w) for w in (y-c).T]
 print(s,'bins',[(int(sum(band==i)),*np.median(R[s][[0,4,5]][:,band==i],1).round(2).tolist()) for i in range(len(bins)-1)])
write('results','id country station period north_km coast_km atlantic_km lat lon elevation frozen_R2 frozen_RMSE frozen_gain_vs_wind blocked_R2 SST_gain SST_gain_given_Atlantic RMSE_reduction raw_breaks residual_breaks',rows)
write('predictions','period id year observed frozen blocked wind_trend wind_trend_sea',details)
for s,yr in [('Annual','1988'),('Annual','2014'),('Winter','1988'),('Spring','1988'),('Autumn','1999'),('Summer','2014')]:
 a=np.array([yr in r[s.lower()] for r in st]);b=np.array([yr in v for v in hits[s]])
 print(s,yr,a.sum(),(a&b).sum(),b.sum(),[(np.count_nonzero(a&(band==i))) for i in range(7)],'median gains',np.median(R[s][4,a]).round(3),np.median(R[s][4,~a]).round(3))
print('extent',X.min(),X.max(),Y.min(),Y.max(), 'countries',len(set(countries)))
print('near',Counter(countries[d<500]))
print('far',Counter(countries[d>=500]))
print('below coords',[(r['station'],round(d[i])) for i,r in enumerate(st) if d[i]<100])
groups=[d<250,(d>=250)&(d<500),(d>=500)&(d<750),(d>=750)&(d<1000),d>=1000]
def med(gr):
 return [(int(a.sum()),*[round(float(np.median(R[s][4,a])),3) for s in seasons]) for a in gr if a.any()]
for mask in [coast>=100,~np.isin(countries,['Germany','Netherlands']),(lat>=47)&(lat<=55)&(lon>=3)&(lon<30)]:
 print('check',med([a&mask for a in groups]))
for s,yr in [('Annual','1988'),('Annual','2014'),('Winter','1988'),('Spring','1988'),('Autumn','1999')]:
 a=np.array([yr in r[s.lower()] for r in st])
 print(s,yr,[(int((a&u).sum()),int(u.sum())) for u in [d<500,d>=500,d>=1000]],'controls',*[int(sum(a&np.array([yr in v for v in m[s]]))) for m in [control,plus,hits]])
both=np.array([all(y in r['annual'] for y in ['1988','2014']) for r in st])
for mask in [np.ones(len(d),bool),~np.isin(countries,['Germany','Netherlands']),coast>=100]:
 print('both',[(int(sum(a&both&mask)),int(sum(a&mask))) for a in [d<500,d>=500,d>=1000]])
for s in seasons:
 print(s,'within500 outside500',[(round(float(np.median(R[s][0,a])),2),round(float(np.median(R[s][4,a])),2)) for a in [d<500,d>=500,d>=1000]])
write('overlap','id period observed maritime wind_trend wind_trend_sea',([r['id'],s,r[s.lower()],hits[s][i],control[s][i],plus[s][i]] for i,r in enumerate(st) for s in seasons))
print('medians',med(groups))
for a in groups:print('bands',int(sum(a&both)),int(sum(a)),[round(float(np.median(R[s][0,a])),2) for s in seasons])
for s in seasons:
 Z=np.column_stack([np.ones(len(d)),lat,lon,elev,coast,atl,d/500])
 print('partial',s,np.linalg.lstsq(Z,R[s][4],rcond=None)[0][-1])
for i,r in enumerate(st):
 if r['station'] in ['De Bilt','Uccle','Prague','Kremsmuenster','Potsdam','Moscow','Bremen','Warsaw','Berlin Tempelhof','Lindenberg','Graz','Kiev','Brest']:print(r['station'],d[i],coast[i],r['annual'],[round(float(R[s][4,i]),2) for s in seasons])
land=json.load(open('land.json'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap,BoundaryNorm
palette=['#a06143','#e4c57e','#99caba','#399c98','#116580','#192b58']
edges=[-2,0,.05,.1,.2,.3,2]
cmap=ListedColormap(palette);norm=BoundaryNorm(edges,len(palette))
fig,axs=plt.subplots(2,2,figsize=(11,12.4))
fig.subplots_adjust(left=.035,right=.965,top=.858,bottom=.092,hspace=.11,wspace=.028)
fig.text(.045,.951,'Where North Sea temperature improves the model',fontsize=20,weight='bold',color='#162f47')
fig.text(.045,.917,'Gain in held-out R² over wind and a linear trend   /   162 stations   /   1961–2025',size=12,color='#42586b')
for i,name in enumerate(['< 0','0–.05','.05–.10','.10–.20','.20–.30','≥ .30']):
 fig.text(.05+i*.112,.882,'●',color=palette[i],size=16)
 fig.text(.073+i*.112,.884,name,fontsize=10,color='#162f47')
fig.text(.739,.883,'○  Exact break in labelled year',size=10)
for ax,s,yr in zip(axs.flat,seasons[1:],['1988','1988','2014','1999']):
 ax.set_facecolor('#e2eef5')
 ax.add_collection(PolyCollection(land,closed=True,facecolors='#faf9f4',edgecolors='#a1b3b9',linewidths=.38))
 ax.set(xlim=(2510,6580),ylim=(1540,5690),aspect='equal',xticks=[],yticks=[])
 ax.spines[:].set_visible(False)
 use=np.array([yr in r[s.lower()] for r in st])
 ax.scatter(X[use],Y[use],s=54,facecolors='none',edgecolors='#0a1a2e',linewidths=.95)
 ax.scatter(X,Y,c=R[s][4],cmap=cmap,norm=norm,s=24,edgecolors='white',linewidths=.4)
 ax.set_title(s+'   /   '+yr+'  ·  '+str(use.sum())+' matches',loc='left',size=12,weight='bold',color='#17354b',pad=6)
 ax.text(3970,3710,'North\nSea',ha='center',color='#506c80',fontsize=7,style='italic')
fig.text(.05,.048,'Rings mark breaks in observed seasonal means. The annual 2014 peak rarely appeared in summer itself.',size=11,color='#17354b')
fig.text(.05,.024,'KNMI   /   NOAA GHCN-M, ERSSTv5 and NCEP–NCAR   /   Natural Earth   •   Each dot is a station. No interpolation.',size=9,color='#526475')
fig.savefig('seasons.png',dpi=165)
data=[[r['station'],r['country'],r['id'],*map(lambda a:float(a[i]),[X,Y,d,coast,elev,lat,lon]),[[*R[s][:,i].round(5).tolist(),r[s.lower()],hits[s][i],control[s][i],plus[s][i]] for s in seasons]] for i,r in enumerate(st)]
if Path('template.html').exists():Path('atlas.html').write_text(Path('template.html').read_text(encoding='utf8').replace('LAND_JSON',json.dumps(land)).replace('STATIONS_JSON',json.dumps(data)),encoding='utf8')
fig,(ax,hist)=plt.subplots(1,2,figsize=(12,6.6),gridspec_kw={'width_ratios':[1.1,1]})
fig.subplots_adjust(left=.035,right=.96,top=.81,bottom=.115,wspace=.16)
fig.text(.04,.915,'Where 1988 and 2014 appear together',size=22,weight='bold',color='#17354b')
fig.text(.04,.856,'Exact annual breaks   /   162 stations   /   Distance to the nearest North Sea coastline',size=12,color='#405465')
ax.set_facecolor('#e2eef5')
ax.add_collection(PolyCollection(land,closed=True,facecolors='#faf9f4',edgecolors='#a1b3b9',linewidths=.4))
ax.set(xlim=(2510,6580),ylim=(1540,5690),aspect='equal',xticks=[],yticks=[])
ax.spines[:].set_visible(False)
matches=np.array([int('1988' in r['annual'])+2*int('2014' in r['annual']) for r in st])
for i,lab,c in [(3,'Both','#005f63'),(1,'1988 only','#7862ad'),(2,'2014 only','#d16a2a'),(0,'Neither','#99a5b2')]:
 sel=matches==i;ax.scatter(X[sel],Y[sel],s=32,color=c,edgecolors='white',linewidths=.5,label=lab)
ax.legend(loc='lower left',ncol=2,fontsize=9,framealpha=.95)
hist.set_title('Share with both dates',loc='left',size=14,weight='bold',color='#17354b')
for i,(m,lab) in enumerate(zip(groups,['Under 250 km','250–500 km','500–750 km','750–1,000 km','1,000 km or more'])):
 prop=100*sum(both&m)/sum(m)
 hist.barh(4-i,100,color='#e7edee',height=.32);hist.barh(4-i,prop,color='#046e6e',height=.32)
 hist.text(0,4-i+.29,lab,color='#17354b',size=11)
 hist.text(100,4-i+.29,f'{int(sum(both&m))} / {sum(m)}    {prop:.0f}%',ha='right',size=11,weight='bold',color='#17354b')
hist.set(ylim=(-.4,4.9),xlim=(0,100),yticks=[],xticks=[])
hist.spines[:].set_visible(False)
fig.text(.04,.048,'KNMI and NOAA GHCN-M   /   Natural Earth   •   Annual means from 1961–2025. Distance bands describe the sample, not a physical limit.',size=10,color='#405465')
fig.savefig('annual.png',dpi=150)
