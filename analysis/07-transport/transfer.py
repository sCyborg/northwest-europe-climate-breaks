from analyze import *
rng=np.random.default_rng(12871)
history=load('seasonal_history')
H=lambda k:np.array([float(r[k]) for r in history]).reshape(5,162,65).transpose(0,2,1)
temps,contact,landtime,duration,thermal,ocean,hits=[H(k) for k in ['observed','hit_pct','final_land_h','NS_h_per_arrival','thermal','NS_SST_C','hits']]
allrows=[];comp=[];masks=[]
cc,ci=np.unique(countries,return_inverse=True)
for ii,s in enumerate(['Annual','Winter','Spring','Summer','Autumn']):
 y=temps[ii];target=y-y[:25].mean(0)
 f={r[1]:np.array(r[2:],float) for r in features if r[0]==s}
 base=np.c_[f['uwnd NW Europe'],f['vwnd NW Europe'],f['sst North Sea'],ix]
 z=(base-base[:25].mean(0))/base[:25].std(0)
 attr=np.column_stack([lat,lon,elev,coast]);attr=(attr-attr.mean(0))/attr.std(0)
 core=np.concatenate([np.broadcast_to(z[:,None,:],(65,162,4)),(z[:,None,:,None]*attr[None,:,None,:]).reshape(65,162,-1)],2)
 def field(c):
  return z[:,None,:]*((c-c.mean())/c.std())[None,:,None]
 def solve(fields):
  mat=np.concatenate([core]+fields,axis=2)
  pred=np.zeros_like(target[25:])
  for country in cc:
   test=countries==country
   a=mat[:25,~test].reshape(-1,mat.shape[2]);v=target[:25,~test].ravel()
   pred[:,test]=mat[25:,test]@np.linalg.solve(a.T@a+50*np.eye(a.shape[1]),a.T@v)
  return (pred-target[25:])**2
 distance=field(np.log1p(d/100));freq=field(contact[ii,:25].mean(0))
 def dev(c):
  v=c-c[:25].mean(0)
  return (v/v[:25].std())[:,:,None]
 dynamic=[dev(a[ii]) for a in [contact,duration,thermal]]
 opts={'log_distance':[distance],'raw_distance':[field(d)],'frequency':[freq],'residence':[field(duration[ii,:25].mean(0))],'both':[distance,freq],'dynamic':[distance]+dynamic,'frequency_dynamic':[freq]+dynamic}
 mse={k:solve(v) for k,v in opts.items()}
 old=[r for r in load('station_results') if r['season']==s]
 for k,q in [('log_distance','space_distance_rmse'),('frequency','space_hit_rmse')]:
  assert np.allclose(mse[k].mean(0)**.5,[float(r[q]) for r in old])
 # joint country and five-year blocks, same weights on each model, fixed held-out predictions
 w=rng.multinomial(len(cc),[1/len(cc)]*len(cc),size=3000)[:,ci]
 w=w/w.sum(1,keepdims=True)
 u=np.repeat(rng.multinomial(8,[1/8]*8,size=3000),5,axis=1)/40
 def boot(v):return ((w@v.T*u).sum(1))**.5
 ref=boot(mse['log_distance'])
 print(s)
 for k,v in mse.items():
  delta=boot(v)-ref
  r=[s,k,np.sqrt(v.mean()),np.sqrt(np.mean([v[:,ci==i].mean() for i in range(len(cc))])),*np.quantile(delta,[.025,.975])]
  comp.append(r);print(k,np.round(r[2:],4))
 for i,r in enumerate(st):
  enough=hits[ii,:,i].min()>=10
  bst=cuts(ocean[ii,:,i]) if enough else 'insufficient'
  allrows.append([r['id'],s,bst,*[rm0[:,i].mean()**.5 for rm0 in mse.values()]])
 print('sst',Counter(v for r in allrows if r[1]==s for v in r[2].split()).most_common(10))
 for name,mask in [('NL',countries=='Netherlands'),('all',d>=0),('near',d<500),('far',d>=500)]:
  for k,arr in [('contact',contact),('duration',duration),('thermal',thermal),('landtime',landtime)]:
   t=arr[ii][:,mask].mean(1)
   masks.append([s,name,k,cuts(t),*t])
 print('NL',[(q[2],q[3]) for q in masks if q[0]==s and q[1]=='NL'])
write('transfer','period model RMSE equal_country_RMSE low_difference high_difference',comp)
write('transfer_station','id period sst_breaks '+' '.join(opts),allrows)
write('regional','period region series breaks '+' '.join(map(str,years)),masks)
