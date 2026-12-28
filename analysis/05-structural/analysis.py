import numpy as np,csv
def save(name,cols,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(cols.split());w.writerows(rows)
years=np.arange(1961,2026);N=len(years)
with open('features.csv') as f:features=list(csv.reader(f))[1:]
with open('predictions.csv') as f:pred=list(csv.DictReader(f))
def dataset(s):
 keys=[r[1] for r in features if r[0]==s]
 x=np.array([r[2:] for r in features if r[0]==s],float).T
 p=[r for r in pred if r['period']==s and r['model']=='physics' and r['validation']=='blocked']
 assert np.array_equal([int(r['year']) for r in p],years)
 return keys,x,np.array([float(r['actual']) for r in p])
keys,x,y=dataset('Autumn')
def ridge(x,y,n=25,a=5):
 z=(x-x[:n].mean(0))/x[:n].std(0)
 b=np.linalg.solve(z[:n].T@z[:n]+a*np.eye(x.shape[1]),z[:n].T@(y[:n]-y[:n].mean(0)))
 return y[:n].mean(0)+z@b,z,b
p,z,b=ridge(x,y)
orig=[float(r['predicted']) for r in pred if r['period']=='Autumn' and r['model']=='physics' and r['validation']=='frozen']
assert np.allclose(p[25:],orig)
def stats(p,y,n=25):
 e=p[n:]-y[n:];return [np.mean(e),np.mean(e**2)**.5,1-np.mean(e**2)/np.var(y[n:]),np.std(e)]
r=[]
for i,k in enumerate(keys):
 q=ridge(np.delete(x,i,axis=1),y)[0]
 r.append([k,b[i],z[25:,i].mean(),(z[25:,i]*b[i]).mean(),(z[-10:,i]*b[i]).mean(),sum((x[25:,i]>max(x[:25,i]))|(x[25:,i]<min(x[:25,i]))),*stats(q,y)])
 print(k,np.round(r[-1][1:],3))
save('contributions','feature beta_per_training_SD mean_z contribution last10 outside_range omit_bias omit_RMSE omit_R2 omit_error_SD',r)
print('means',y[:25].mean(),y[25:].mean(),p[25:].mean(),stats(p,y))
for ix in [[4],[2,3,4],[2,3,4,8],[2,3,4,9],[4,9],[2,3,4,6,7,8]]:
 print(ix,np.round(stats(ridge(x[:,ix],y)[0],y),3))
def basis(a):
 q,r=np.linalg.qr(a)
 assert np.min(np.abs(np.diag(r)))>1e-8
 return q
rng=np.random.default_rng(81527)
def run(s,idx,h,label,L=4999):
 keys,x,y=dataset(s);x=x[:,idx];keys=[keys[i] for i in idx]
 x=(x-x.mean(0))/x.std(0)
 X=np.c_[np.ones(N),x];q=basis(X);k=len(idx)
 cut=np.arange(h,N-h+1);T=(np.arange(N)[:,None]>=cut).astype(float)
 def residual(a):return a-q@(q.T@a)
 W=residual(T);W/=np.linalg.norm(W,axis=0)
 solo=[];joint=[]
 for j in range(len(cut)):
  a=residual(x*T[:,j,None]);a-=np.outer(W[:,j],W[:,j]@a)
  solo.append(a/np.linalg.norm(a,axis=0));joint.append(basis(a) if h>k+1 else None)
 e=residual(y);u=e/np.sqrt(1-(q*q).sum(1));fit=y-e
 j=np.argmax((W.T@e)**2);jump=W[:,j]*(W[:,j]@e)
 signs=np.repeat(rng.choice([-1.,1.],size=((N+2)//3,L)),3,axis=0)[:N]
 E=residual(np.column_stack([e,u[:,None]*signs,jump[:,None]+(e-jump)[:,None]*signs]))
 rss=(E*E).sum(0)-(W.T@E)**2
 for mode,arr,df in [('joint',joint,k),('single',solo,1)]:
  if (mode=='joint' and h<=k+1) or (mode=='single' and h==16):continue
  F=[]
  for j,m in enumerate(arr):
   gain=(m.T@E)**2
   if mode=='joint':gain=gain.sum(0,keepdims=True)
   F.append(gain/(rss[j]-gain)*(N-k-2-df)/df)
  F=np.array(F);mx=F.max(axis=(0,1))
  for col in range(F.shape[1]):
   j=F[:,col,0].argmax();obs=F[j,col,0]
   prob=lambda dist:(1+sum(dist>=obs))/(L+1)
   rec=[s,label,h,mode,'all' if mode=='joint' else keys[col],years[cut[j]],obs,prob(F[:,col,1:L+1].max(0)),prob(mx[1:L+1]),prob(mx[L+1:])]
   tests.append(rec)
   if mode=='joint' or obs==mx[0]:print(s,label,mode,rec[4],rec[5],np.round(rec[6:],4))
   for jj,i in enumerate(cut):profiles.append([*rec[:5],years[i],F[jj,col,0]])
tests=[];profiles=[]
for s in ['Annual','Winter','Spring','Summer','Autumn']:
 run(s,list(range(11)),10,'full')
 run(s,list(range(11)),16,'full')
 run(s,[2,3,4,6,7,8],10,'six')
 run(s,[2,3,4],10,'wind_sea')
save('tests','period model min test feature peak F p_dates p_search p_step_null',tests)
save('profiles','period model min test feature year F',profiles)
experiments=[]
for s in ['Annual','Winter','Spring','Summer','Autumn']:
 _,X,Y=dataset(s)
 for n in range(17,41):
  for name,ids in [('full',list(range(11))),('no_global',[i for i in range(11) if i!=8]),('wind_sea',[2,3,4]),('wind_sea_global',[2,3,4,8]),('no_ocean',[0,1,2,3,6,7,8,10])]:
   m=X[:,ids]
   pp,zz,bb=ridge(m,Y,n)
   experiments.append([s,years[n-1],name,*stats(pp,Y,n),bb[ids.index(8)]/m[:n,ids.index(8)].std() if 8 in ids else ''])
save('windows','period trained_through model bias RMSE R2 error_SD global_beta',experiments)
for s in ['Annual','Winter','Spring','Summer','Autumn']:
 scores=np.array([r[4] for r in experiments if r[0]==s]).reshape(-1,5)
 print(s,'1985',scores[8].round(3),'wins',np.sum(scores<scores[:,0:1],0),'median',np.median(scores,0).round(3))
print('global raw ranges',x[:25,8].min(),x[:25,8].max(),x[25:,8].mean(),sum(x[25:,8]>x[:25,8].max()))
print('global slopes',[r[-1] for r in experiments if r[0]=='Autumn' and r[2]=='full' and r[1] in (1980,1985,1990,1995,2000)])
for a in [slice(0,25),slice(25,None),slice(None)]:
 print(np.corrcoef(x[a,8],x[a,4])[0,1],np.linalg.lstsq(np.c_[np.ones(N),x][a],y[a],rcond=None)[0][9])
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
plotdata=[]
for name,ids in [('full',list(range(11))),('no_global',[i for i in range(11) if i!=8]),('wind_sea',[2,3,4])]:
 q=ridge(x[:,ids],y)[0]
 print(name,'residual breaks',[(h,[1986+i for i in steps(y[25:]-q[25:],h)[0][1]]) for h in [8,10,12]])
 plotdata.append(q)
save('autumn','year observed full no_global wind_sea',zip(years,y,*plotdata))
for a in [slice(0,25),slice(25,None)]:
 v=x[a][:,[8,4]];t=basis(np.c_[np.ones(N),years][a]);d=v-t@(t.T@v)
 print('detrended correlation',np.corrcoef(d.T)[0,1])
# Fixed observed predictor trajectories, constant slopes under two illustrative data-generating models
for ids in [list(range(11)),[2,3,4]]:
 A=basis(np.c_[np.ones(N),x[:,ids]])
 fit=A@(A.T@y);e=(y-fit)/np.sqrt(1-(A*A).sum(1))
 rng=np.random.default_rng(9521)
 sim=fit[:,None]+e[:,None]*np.repeat(rng.choice([-1.,1.],size=(22,10000)),3,axis=0)[:N]
 err=(ridge(x,sim)[0]-sim)[25:]
 print('stable simulation',len(ids),np.mean(np.mean(err,0)>=stats(p,y)[0]),np.mean((err**2).mean(0)**.5>=stats(p,y)[1]))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,(ax,ax2)=plt.subplots(2,1,figsize=(11,7.6),gridspec_kw={'height_ratios':[1.2,1]})
fig.subplots_adjust(left=.085,right=.963,top=.81,bottom=.13,hspace=.55)
fig.text(.055,.923,'Why the autumn model ran too warm',fontsize=21,weight='bold',color='#17354b')
fig.text(.055,.87,'Dutch September–November mean   /   Eight KNMI stations   /   Models use observed conditions in each test year',color='#3f5b69',fontsize=11)
colors=['#c44c1f','#8664ac','#007b76']
labels=['All 11 inputs','Without global anomaly','North Sea + wind']
ax.set_title('Trained on 1961–1985     /     Autumn temperature (°C)',loc='left',size=12,weight='bold')
for i in [0,2]:ax.plot(years[25:],plotdata[i][25:],color=colors[i],lw=2,label=labels[i])
ax.plot(years[25:],y[25:],color='#17354b',ls='--',marker='o',ms=3,label='Observed',lw=1.3)
ax.legend(frameon=False,ncol=3,loc='upper left',fontsize=9)
ax.set(xlim=(1985.5,2025.5),ylim=(8,17),xticks=[1986,1990,1995,2000,2005,2010,2015,2020,2025])
ax2.set_title('Error through 2025 by final training year     /     RMSE (°C), lower is better',loc='left',size=12,weight='bold')
for i,name in enumerate(['full','no_global','wind_sea']):
 rows=[r for r in experiments if r[0]=='Autumn' and r[2]==name]
 ax2.plot([r[1] for r in rows],[r[4] for r in rows],marker='o',ms=3,lw=2,color=colors[i],label=labels[i])
ax2.set(ylim=(0,2.1),xlim=(1976.5,2000.5),xticks=[1977,1980,1985,1990,1995,2000])
ax2.legend(frameon=False,ncol=3,fontsize=9,loc='upper right')
for a in [ax,ax2]:
 a.spines[:].set_visible(False);a.tick_params(length=0,pad=6,colors='#405465');a.grid(axis='y',alpha=.2)
fig.text(.055,.036,'KNMI, NOAA PSL and CPC, NASA GISTEMP v4   /   The 24 training windows overlap. Model comparisons are exploratory.',size=10,color='#405465')
fig.savefig('autumn.png',dpi=155)
