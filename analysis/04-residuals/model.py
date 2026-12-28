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
def read(p):
 with open(p+'.csv') as f:return {k:np.array(v,float) for k,*v in csv.reader(f)}
D=read('inputs')
with open('physics-monthly.csv') as f:
 r=csv.reader(f);next(r)
 for k,*v in r:
  if k in D:assert np.allclose(D[k][3:],np.array(v,float))
with open('global.csv') as f:
 r=csv.reader(f);next(r);next(r);D['Global']=np.array([a for row in r if row and row[0].isdigit() and 1960<=int(row[0])<=2025 for a in row[1:13]],float)[8:]
T={k:v for k,v in read('temperatures').items() if len(k)==3}
assert len(T)==8
years=np.arange(1961,2026);ix=np.arange(65)
days=np.array([calendar.monthrange(i//12,i%12+1)[1] for i in range(1960*12+8,2026*12)])
def avg(v,j):return (v[j]*days[j]).sum(1)/days[j].sum(1)
def predict(x,y,train,test,alpha):
 m=x[train].mean(0);sd=x[train].std(0);z=(x-m)/sd
 a=z[train];mu=y[train].mean(0)
 return mu+z[test]@np.linalg.solve(a.T@a+alpha*np.eye(x.shape[1]),a.T@(y[train]-mu))
folds=[(ix[(ix<j-1)|(ix>j+5)],ix[j:j+5]) for j in range(0,65,5)]
R=[];P=[];B=[];V={};features=[]
for s,start,n in zip(['Annual','Winter','Spring','Summer','Autumn'],[4,3,6,9,12],[12,3,3,3,3]):
 j=ix[:,None]*12+start+np.arange(n)
 t=np.column_stack([avg(v,j-3) for v in T.values()])
 y=np.column_stack([t.mean(1),t]);Y=y[:,0]
 f={k:avg(v,j) for k,v in D.items()}
 for k in ['sst North Sea','soilw NW Europe']:
  f['prior3 '+k]=avg(D[k],j[:,0,None]+np.arange(-3,0))
 for k,v in f.items():features.append([s,k,*v])
 x=np.column_stack(list(f.values()))
 configs={'physics':(x,5),'global':(x[:,[8]],0),'linear':(ix[:,None],0),'no_local':(x[:,[0,1,2,3,5,8,9,10]],5),'circulation':(x[:,:4],5),'weak':(x,1),'strong':(x,15)}
 for name,(a,pen) in configs.items():
  for method,split in [('early',[(ix[:17],ix[17:])]),('blocked',folds),('frozen',[(ix[:25],ix[25:])]),('rolling',[(ix[:i],ix[i:i+1]) for i in range(25,65)])]:
   pred=np.full_like(y,np.nan)
   for train,test in split:pred[test]=predict(a,y,train,test,pen)
   keep=np.isfinite(pred[:,0]);u=years[keep];err=(y-pred)[keep];e=err[:,0]
   V[s,name,method]=(u,Y[keep],pred[keep,0])
   R.append([s,name,method,len(u),np.sqrt(np.mean(e**2)),np.abs(e).mean(),e.mean(),1-e@e/np.sum((Y[keep]-Y[keep].mean())**2)])
   P.extend([s,name,method,i,z,p,z-p] for i,z,p in zip(u,Y[keep],pred[keep,0]))
   for label,vec in [('NL',e)]+(list(zip(T,err[:,1:].T))+[('raw',Y[keep])] if name=='physics' else []):
    for h in ([10,8,12] if label in ['NL','raw'] else [10]):
     models=steps(vec,h);b,p=models[0];delta=min(b0 for b0,p0 in models if not p0)-min(b0 for b0,p0 in models if p0)
     B.append([s,name,method,label,h,' '.join(str(u[i]) for i in p),round(delta,3),' '.join('%.4f'%q.mean() for q in np.split(vec,p))])
write('breaks','period model validation series minimum breaks BIC_gain_best_break_vs_constant means',B)
write('metrics','period model validation N RMSE MAE bias_actual_minus_prediction R2',R)
write('predictions','period model validation year actual predicted residual',P)
write('features','period feature '+' '.join(map(str,years)),features)
for row in B:
 if row[3] in ['NL','raw'] and row[4]==10 and (row[1]=='physics' or row[2]=='blocked'):print(*row[:7])
for row in R:
 if row[1] in ['physics','linear','global'] and row[2]=='frozen':print(*row[:3],*[round(v,3) for v in row[4:]])
sweep=[]
for s in ['Annual','Winter','Spring','Summer','Autumn']:
 x=np.array([v[2:] for v in features if v[0]==s]).T
 y=V[s,'physics','blocked'][1]
 for n0 in range(17,36):
  u=years[n0:];err=y[n0:]-predict(x,y,ix[:n0],ix[n0:],5)
  b,p=steps(err)[0]
  sweep.append([s,years[n0-1],u[0]+10,' '.join(str(u[j]) for j in p),np.sqrt(np.mean(err**2))])
write('cutoffs','period train_through earliest_eligible breaks RMSE',sweep)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(5,2,figsize=(12,8),sharex=True)
fig.subplots_adjust(left=.11,right=.97,top=.83,bottom=.115,hspace=.28,wspace=.10)
fig.text(.03,.93,'Dutch temperatures before and after modelling',weight='bold',size=21,color='#18374b')
fig.text(.03,.886,'Eight-station mean, 1961–2025    /    Five-year blocks held out    /    All panels use °C relative to the series mean or prediction',size=10,color='#365163')
for ax,title in zip(axes[0],['Observed minus long-term mean','Observed minus model prediction']):
 ax.set_title(title,loc='left',size=12,weight='bold',pad=10)
for i,s in enumerate(['Annual','Winter','Spring','Summer','Autumn']):
 u,y,p=V[s,'physics','blocked']
 axes[i,0].set_ylabel(s,rotation=0,ha='right',va='center',labelpad=10,weight='bold')
 for ax,v in zip(axes[i],[y-y.mean(),y-p]):
  ax.plot(u,v,color='#5a798e',lw=1)
  a=np.split(v,steps(v)[0][1])
  ax.step(u,np.concatenate([np.repeat(z.mean(),len(z)) for z in a]),where='mid',color='#bf4e19' if len(a)>1 else '#008477',lw=2)
  for j in steps(v)[0][1]:
   ax.axvline(u[j]-.5,ls=':',color='#bf4e19',alpha=.6)
   ax.text(u[j]-.5,.93,str(u[j]),transform=ax.get_xaxis_transform(),ha='center',va='top',color='#af4313',size=9,bbox=dict(facecolor='white',edgecolor='none',pad=.4))
  limit=np.ceil(abs(y-y.mean()).max());ax.set(xlim=(1960,2026),ylim=(-limit,limit),yticks=[-limit,0,limit])
  ax.spines[:].set_visible(False);ax.grid(axis='y',alpha=.18);ax.tick_params(length=0,pad=4,labelsize=9)
fig.text(.035,.035,'Orange lines show fitted changes in level. Green indicates one fitted level. Both panels use the same vertical scale within each row.',size=10)
fig.savefig('residuals.png',dpi=155)
