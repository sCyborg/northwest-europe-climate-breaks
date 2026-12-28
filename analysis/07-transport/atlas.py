from analyze import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import ListedColormap,BoundaryNorm
import pyproj
land=json.load(open('land.json'))
rows=load('station_results');hist=load('seasonal_history')
seasons=['Annual','Winter','Spring','Summer','Autumn']
R=[[r for r in rows if r['season']==s] for s in seasons]
p=pyproj.Transformer.from_crs(4326,3035,always_xy=True).transform
dates=[];pts=[]
for year in years:
 z=np.load(f'calc/{year}-8.npz')
 for j in [1,4,7,10]:
  dates.append(z['dates'][j].split('T')[0])
  q=z['paths'][j];pts.append(np.stack(p(q[:,:,0].astype(float),q[:,:,1].astype(float)),axis=2)/1000)
pts=np.array(pts)
F=np.array([r['hit_pct'] for r in hist],float).reshape(5,162,65)
data=[]
for i,r in enumerate(st):
 stats=[];br=[]
 for rows0 in R:
  a=rows0[i]
  v=[float(a[k]) for k in ['hit_pct','NS_hours_if_hit','land_since_NS_h','final_land_h','NS_SST_C','route_SST_C','all_land_h']]
  v.insert(5,float(a['ns_r2'])-float(a['base_r2']))
  stats.append([round(x,3 if j==5 else 1) if np.isfinite(x) else None for j,x in enumerate(v)])
  br.append([a[k] for k in ['air_breaks','hit_breaks','hours_breaks','thermal_breaks']])
 data.append(dict(id=r['id'],name=r['station'],country=r['country'],km=d[i],pos=[round(X[i],2),round(Y[i],2)],stats=stats,breaks=br,lines=[q.round(1).tolist() if np.isfinite(q).all() else None for q in pts[:,i]],freq=F[:,i].round(1).tolist()))
template=Path('template.html').read_text(encoding='utf8')
for k,v in [('LAND_JSON',land),('DATA_JSON',data),('DATES_JSON',dates)]:template=template.replace(k,json.dumps(v,separators=(',',':'),allow_nan=False))
Path('transport.html').write_text(template,encoding='utf8')
palette=['#c2b4a9','#ead290','#91ccba','#339a96','#116580','#192b58']
edges=[-1,5,10,20,40,60,101];cmap=ListedColormap(palette);norm=BoundaryNorm(edges,len(palette))
fig,axs=plt.subplots(2,2,figsize=(11,12.4))
fig.subplots_adjust(left=.035,right=.965,top=.858,bottom=.092,hspace=.11,wspace=.028)
fig.text(.045,.951,'Where incoming air crossed the North Sea',fontsize=21,weight='bold',color='#162f47')
fig.text(.045,.917,'Share of 72-hour back trajectories   /   162 stations   /   Four arrivals per day, 1961–2025',size=12,color='#42586b')
for i,name in enumerate(['<5%','5–10%','10–20%','20–40%','40–60%','≥60%']):
 fig.text(.05+i*.148,.882,'●',color=palette[i],size=16)
 fig.text(.073+i*.148,.884,name,fontsize=10,color='#162f47')
for ax,s,z in zip(axs.flat,seasons[1:],R[1:]):
 ax.set_facecolor('#e2eef5')
 ax.add_collection(PolyCollection(land,closed=True,facecolors='#faf9f4',edgecolors='#a1b3b9',linewidths=.38))
 ax.set(xlim=(2510,6580),ylim=(1540,5690),aspect='equal',xticks=[],yticks=[])
 ax.spines[:].set_visible(False)
 val=np.array([float(r['hit_pct']) for r in z]);order=val.argsort()
 ax.scatter(X[order],Y[order],c=val[order],cmap=cmap,norm=norm,s=35,edgecolors='white',linewidths=.55)
 ax.set_title(s+'   /   Dutch station median '+str(round(np.median(val[countries=='Netherlands']),1))+'%',loc='left',size=12,weight='bold',color='#17354b',pad=6)
 ax.text(3970,3710,'North\nSea',ha='center',color='#506c80',fontsize=7,style='italic')
fig.text(.05,.048,'Contact means at least one 45-minute midpoint over North Sea water. Dots show stations, with no interpolation.',size=10,color='#17354b')
fig.text(.05,.024,'NOAA PSL NCEP–NCAR Reanalysis 1 at 10 m   /   Natural Earth   /   Horizontal transport estimates only',size=9,color='#526475')
fig.savefig('exposure.png',dpi=155)
