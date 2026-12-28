from base import *
for h in [5,7,14,30]:
 v=[r for r in load('validation') if int(r['days'])==h and r['level']=='925']
 print(h,'agreement sep bias',np.mean([float(r['same_region']) for r in v]),np.median([float(r['median_km']) for r in v]),np.round([float(r['daily_minus_six_meanbias']) for r in v],2))
sel=[('Winter','1988'),('Autumn','1999'),('Annual','2014')]
for g in ['NL','Europe']:
 for s,year in sel:
  def get(f):return [r for r in load(f) if r['group']==g and r['season']==s and r.get('boundary',year)==year]
  print(g,s,year)
  for r in get('mix'):
   print(r['level'],r['days'],np.round([float(r[k]) for k in ['delta_source','between_regions','within_regions','total_variation']],3))
  for r in get('trend_check'):
   if r['days']=='5' and r['level']=='925':
    print(r['metric'],r['level_breaks'] or '-',round(float(r['linear_per_decade']),2),round(float(r['levels_minus_linear_BIC']),1),r['step_added_to_trend'] or '-')
  for r in get('search_tests'):
   if r['days']=='5' and r['level']=='925':print(r['metric'],r['strongest'],r['p_family'])
  for r in get('source_regions'):
   if r['days']=='5' and r['level']=='925' and float(r['share_before'])>.05:
    print(r['region'],np.round([100*float(r['share_before']),100*float(r['share_after']),float(r['T_after'])-float(r['T_before']),float(r['pressure_after'])-float(r['pressure_before'])],2))
