from analyze import *
rs=load('station_results')[:162];freq=np.array([float(r['hit_pct']) for r in rs])
both=np.array(['1988' in r['air_breaks'] and '2014' in r['air_breaks'] for r in rs])
def auc(a,b):
 z=a[b,None]-a[None,~b];return ((z>0)+.5*(z==0)).mean()
for sel in [d> -1,~np.isin(countries,['Germany','Netherlands']),d<1000]:
 print('AUC distance/exposure',auc(-d[sel],both[sel]),auc(freq[sel],both[sel]))
for i in [250,500,750,1000,5000]:
 a=(d>=i-250 if i!=5000 else d>=1000)&(d<i)
 print(i,'median exposure both / otherwise',[(sum(m),np.median(freq[m]) if m.any() else '-') for m in [a&both,a&~both]])
for row in load('station_results'):
 if row['id']=='260':print(row['season'],*[round(float(row[k]),2) for k in ['hit_pct','NS_hours_if_hit','land_since_NS_h','NS_SST_C']],row['hit_breaks'],row['thermal_breaks'])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt,pyproj
from matplotlib.collections import PolyCollection,LineCollection
from compile_data import read
land=json.load(open('land.json'));p=pyproj.Transformer.from_crs(4326,3035,always_xy=True).transform
fig,axs=plt.subplots(1,3,figsize=(14,6))
fig.subplots_adjust(left=.025,right=.975,top=.75,bottom=.15,wspace=.04)
fig.text(.03,.91,'Three days upstream in winter',fontsize=22,weight='bold',color='#17354b')
fig.text(.03,.84,'One 31 January arrival per year, 1961–2025   /   Each line traces a 72-hour path to the orange station marker.',fontsize=12,color='#426072')
paths=np.array([read(y)['paths'][1] for y in years])
for ax,id in zip(axs,['De Bilt','Berlin Tempelhof','Graz']):
 i=[r['station'] for r in st].index(id)
 q=paths[:,i]
 pts=np.stack(p(q[:,:,0].astype(float),q[:,:,1].astype(float)),axis=2)/1000
 z=np.concatenate((np.tile([[[X[i],Y[i]]]],(65,1,1)),pts),axis=1)
 ax.set_facecolor('#d3e8f4')
 ax.add_collection(PolyCollection(land,closed=True,facecolors='#faf9f4',edgecolors='#a1b3b9',linewidths=.38))
 ax.add_collection(LineCollection(z,linewidths=.85,colors='#035875',alpha=.38))
 ax.set(xlim=(2730,5650),ylim=(1700,4600),aspect='equal',xticks=[],yticks=[])
 ax.spines[:].set_visible(False)
 ax.scatter(X[i],Y[i],c='#ed611e',edgecolors='white',s=75,zorder=8)
 ax.set_title(id+'   /   '+str(round(float(load('station_results')[162+i]['hit_pct']),1))+'%',loc='left',size=13,weight='bold',color='#17354b')
fig.text(.03,.069,'Percentages use all winter arrivals, including those outside the displayed map. NOAA PSL NCEP–NCAR Reanalysis 1 and Natural Earth.',size=11,color='#42586b')
fig.savefig('paths.png',dpi=145)
