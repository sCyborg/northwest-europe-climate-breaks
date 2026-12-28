from analyze import *
def thermal_plot():
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 focus=[('Winter',1988),('Autumn',1999),('Annual',2014)]
 diffs=load('decade_differences')
 fig,axs=plt.subplots(1,3,figsize=(13,5.9))
 fig.subplots_adjust(left=.18,right=.97,top=.72,bottom=.20,wspace=.16)
 fig.text(.04,.90,'Where the Dutch temperature difference appears',size=22,weight='bold',color='#17354b')
 fig.text(.04,.827,'Decade after minus decade before   /   Five-day paths, lower arrival level   /   Eight Dutch stations',size=12,color='#435d72')
 rows=[next(r for r in diffs if r['season']==s and r['boundary']==str(y) and r['group']=='NL' and r['days']=='5' and r['level']=='925') for s,y in focus]
 keys=['observed','arrival_C','source_normal_C','source_anomaly_C','dry_C','remainder_C']
 limit=np.ceil(max(abs(float(r[k])) for r in rows for k in keys)*2)/2+.55
 for i,((s,y),ax,r) in enumerate(zip(focus,axs,rows)):
  vals=[float(r[k]) for k in keys]
  ax.axvline(0,color='#9aacbb',lw=.8);ax.axhline(3.5,color='#ccdadf',lw=.7)
  for j,v in enumerate(vals):
   c=['#264964','#536c82','#187d76' if v>=0 else '#bb552b'][min(2,j)]
   ax.barh(5-j,v,color=c,height=.46)
   ax.text(v+(.05 if v>=0 else -.05),5-j,f'{v:+.2f}',ha='left' if v>=0 else 'right',va='center',color=c,fontsize=10)
  ax.set(xlim=(-limit,limit),ylim=(-.6,5.6),xticks=[],yticks=range(5,-1,-1))
  ax.set_yticklabels(['Station air','Arrival aloft','Origin climatology','Source anomaly','Dry pressure effect','Other change'] if not i else ['']*6)
  ax.set_title(s+'  /  '+str(y),fontsize=14,color='#17354b',weight='bold',pad=12)
  ax.spines[:].set_visible(False);ax.tick_params(length=0,pad=6,colors='#405465')
 fig.text(.04,.103,'The lower four terms sum to the change aloft (°C). The last term includes mixing, clouds, radiation and reconstruction error.',size=11,color='#405465')
 fig.text(.04,.05,'NOAA PSL NCEP–NCAR Reanalysis 1 and KNMI   /   Windows include the boundary year in the later decade.',size=10,color='#405465')
 fig.savefig('heat.png',dpi=155)
def table():
 m=load('regional_breaks');ov=load('overlap');check=load('search_tests')
 for g in ['NL','Europe']:
  for r in m:
   if r['group']==g and r['days']=='5' and r['level']=='925':
    print(g,r['season'],[(k,r[k]) for k in ['source_C','source_anomaly_C','change_C','dry_C','remainder_C','source_theta','theta_change']])
    print('regions',[(k,r[k]) for k in regions if r[k]])
  print('best origins',sorted([(round(float(r['p_family']),4),r['season'],r['days'],r['level'],r['strongest']) for r in check if r['group']==g and r['metric']=='origins'])[:5])
 for r in ov:
  if r['level']=='925' and r['days']=='5' and r['metric'] in ['source_C','source_anomaly_C','change_C','remainder_C','theta_change','source_theta','origin_peak']:
   print(r['season'],r['boundary'],r['metric'],r['observed_count'],r['metric_count'],r['overlap'])
 for r in load('decade_differences'):
  if r['group']=='NL' and r['level']=='925' and r['days'] in ['5','7']:
   print(r['season'],r['boundary'],r['days'],'obs/arrive/src/srcAnom/dT/dry/rem/p',np.round([float(r[k]) for k in ['observed','arrival_C','source_C','source_anomaly_C','change_C','dry_C','remainder_C','source_pressure']],3))
   print('dominant',sorted([(round(float(r[k])*100,1),k) for k in regions],key=lambda t:-abs(t[0]))[:3])
if __name__=='__main__':table();thermal_plot()
