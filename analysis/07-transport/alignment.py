from analyze import *
res=load('station_results');by=load('transfer_station');hist=load('seasonal_history')
H=lambda k:np.array([float(r[k]) for r in hist]).reshape(5,162,65)
air,contact,dur,thermal,route,hits=[H(k) for k in ['observed','hit_pct','NS_h_per_arrival','thermal','NS_SST_C','hits']]
rows=[]
for i,s in enumerate(['Annual','Winter','Spring','Summer','Autumn']):
 r=[q for q in res if q['season']==s]
 q=[q for q in by if q['period']==s]
 assert all(a['id']==b['id'] for a,b in zip(r,q))
 for yr in [1988,1999,2014]:
  def count(rr,k):return np.array([str(yr) in a[k].split() for a in rr])
  a=count(r,'air_breaks');c=count(r,'hit_breaks');h=count(r,'hours_breaks');f=count(r,'thermal_breaks');t=count(q,'sst_breaks')
  ok=np.array([v['sst_breaks']!='insufficient' for v in q])
  rows.append([s,yr,sum(a),sum(c),sum(a&c),sum(h),sum(a&h),sum(f),sum(a&f),sum(ok),sum(t),sum(t&a),sum(ok&a)])
  print(s,yr,*rows[-1][2:])
 for name,mask in [('NL',countries=='Netherlands'),('under500',d<500),('far',d>=500)]:
  print(s,name,'temp gain and NS/all paths gains',np.median([float(j['base_r2']) for j,m in zip(r,mask) if m]),*[round(float(np.median([float(j[k])-float(j['base_r2']) for j,m in zip(r,mask) if m])),3) for k in ['ns_r2','all_r2']])
write('alignment','season year air frequency air_frequency hours air_hours thermal air_thermal SST_eligible SST_breaks air_SST air_eligible',rows)
mask=countries=='Netherlands'
for j,k in enumerate([1988,1988,1988,2014,1999]):
 u=k-1961
 print('Dutch means 10y before to 10y after',j,k,[(round(float(z[j,mask,u-10:u].mean()),2),round(float(z[j,mask,u:u+10].mean()),2)) for z in [air,contact,dur,route]])
print('Dutch annual 2014',[(round(float(z[0,mask,43:53].mean()),2),round(float(z[0,mask,53:63].mean()),2)) for z in [air,contact,dur,route]])
for j in range(5):
 print('no contacts',sum(hits[j].sum(1)==0),'min10',sum(hits[j].min(1)>=10))
