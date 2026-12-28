from analyze import *
def summary():
 results=load('station_results');sens=load('sensitivity')
 stats=[];tab=[]
 for s in ['Annual','Winter','Spring','Summer','Autumn']:
  rows=[r for r in results if r['season']==s]
  def num(name):return np.array([float(r[name]) for r in rows])
  pct=num('hit_pct')
  print('\n',s,'peaks')
  for col in ['hit_breaks','hours_breaks','final_land_breaks','thermal_breaks']:
   counter=Counter(q for r in rows for q in r[col].split())
   print(col,counter.most_common(5),[counter[str(i)] for i in [1988,1999,2014]],'nonempty',sum(bool(r[col]) for r in rows))
   for yr in range(1971,2017):tab.append([s,col,yr,counter[str(yr)]])
  for yr in ['1988','1999','2014']:
   hit=np.array([yr in r['air_breaks'] for r in rows])
   if not hit.any():continue
   print(yr,hit.sum(),'mean contact yes/no',round(pct[hit].mean(),2),round(pct[~hit].mean(),2),'overlap',*[sum(yr in r[c] for r,h in zip(rows,hit) if h) for c in ['hit_breaks','hours_breaks','thermal_breaks']])
  for tag,group in [('Netherlands',countries=='Netherlands'),('All',d>=0),('under250',d<250),('250-500',(d>=250)&(d<500)),('500-750',(d>=500)&(d<750)),('750-1000',(d>=750)&(d<1000)),('1000+',d>=1000)]:
   def med(c):return np.nanmedian(num(c)[group])
   def pool(c):return np.mean(num(c)[group]**2)**.5
   r=[s,tag,int(group.sum()),*[med(c) for c in ['hit_pct','NS_hours_if_hit','land_since_NS_h','final_land_h','NS_SST_C']],pool('space_distance_rmse'),pool('space_hit_rmse'),np.median((num('ns_r2')-num('base_r2'))[group]),np.median((num('all_r2')-num('base_r2'))[group])]
   stats.append(r)
   print(tag,np.round(r[3:],3))
  for h in ['24','48','72']:
   tmp=[r for r in sens if r['season']==s and r['horizon']==h]
   print(h,'exact hit breaks',*[sum(str(yr) in r['hit_breaks'] for r in tmp) for yr in [1988,1999,2014]])
  ex=num('space_hit_rmse');ds=num('space_distance_rmse')
  print('by country wins',sum((ex[countries==k]**2).mean()<(ds[countries==k]**2).mean() for k in set(countries)))
  if s=='Annual':
   both=np.array(['1988' in r['air_breaks'] and '2014' in r['air_breaks'] for r in rows])
   for mask in [pct>=40,(pct>=20)&(pct<40),(pct>=5)&(pct<20),pct<5]:
    print('both',int(sum(mask)),int(sum(both&mask)))
   for i,r in enumerate(rows):
    if r['country']=='Netherlands' or r['station'] in ['Berlin Tempelhof','Uccle','Bremen','Graz','Moscow','Potsdam','Kremsmuenster','Lindenberg']:print(r['station'],np.round([d[i],pct[i],num('NS_hours_if_hit')[i],num('land_since_NS_h')[i],num('NS_SST_C')[i]],2))
 write('by_region','period group N hit_pct NS_hours_if_hit land_since_NS_h final_land_h NS_SST_C spatial_distance_RMSE spatial_exposure_RMSE median_NS_gain median_all_gain',stats)
 write('break_counts','period metric year count',tab)
if __name__=='__main__':summary()
