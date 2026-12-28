from analyze import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap,LogNorm
import shapefile,glob,shapely
from shapely.geometry import shape,box
def world():
 paths=[]
 for r in shapefile.Reader(glob.glob('ne_*.zip')[0]).iterShapes():
  for g in shapely.get_parts(shapely.make_valid(shape(r.__geo_interface__))):
   if g.area>.05 and g.geom_type=='Polygon':paths.append(np.asarray(g.exterior.xy).T)
 return paths
def maps(sample=False):
 hist=np.zeros((4,36,144))
 counts=np.zeros(4)
 for yr in ([1961,1962,1963] if sample else years):
  a=np.load(f'endpoints/{yr}.npy',mmap_mode='r')
  for k in range(4):
   x=a[:,0,groups['NL'],2+7*k].ravel();y=a[:,0,groups['NL'],3+7*k].ravel()
   hist[k]+=np.histogram2d(y,x,bins=[np.arange(0,90.01,2.5),np.arange(-180,180.01,2.5)])[0]
   counts[k]+=len(x)
 np.save('density',hist)
 rows=hist.sum((1,2));print(rows/counts)
 render(hist,counts)
def render(hist,counts):
 paths=world()
 colors=LinearSegmentedColormap.from_list('freq',['#eff5ee','#cae5da','#8acbc0','#438e9f','#185272','#30264e','#962f4a','#e97039','#ffce59'])
 fig,axs=plt.subplots(2,2,figsize=(14,7.6))
 fig.subplots_adjust(left=.025,right=.975,bottom=.22,top=.81,hspace=.22,wspace=.04)
 fig.text(.035,.919,'Looking back from the Netherlands',size=23,weight='bold',color='#17354b')
 fig.text(.035,.866,'Daily 3D endpoints at four lookback times   /   Eight stations, 1961–2025   /   Lower arrival level (92.5% of surface pressure)',size=12,color='#405465')
 for k,ax in enumerate(axs.flat):
  m=hist[k]*100/counts[k]
  ax.set_facecolor('#f6f7f5')
  im=ax.imshow(np.ma.masked_less(m,.002),origin='lower',extent=(-180,180,0,90),aspect='auto',norm=LogNorm(.002,2),cmap=colors)
  ax.add_collection(PolyCollection(paths,closed=True,facecolors='none',edgecolors='#233850',linewidths=.32,alpha=.72))
  ax.scatter([5.2],[52.1],s=85,marker='*',edgecolors='#193147',facecolors='white',linewidths=.7)
  ax.set(xlim=(-180,180),ylim=(0,90),xticks=[],yticks=[])
  ax.spines[:].set_visible(False)
  ax.set_title(str(horizons[k])+' days earlier',loc='left',size=13,color='#17354b',weight='bold',pad=5)
 cax=fig.add_axes([.035,.131,.48,.019])
 cb=fig.colorbar(im,cax=cax,orientation='horizontal',ticks=[.002,.01,.05,.2,1,2])
 cb.ax.set_xticklabels(['0.002%','0.01%','0.05%','0.2%','1%','2%+']);cb.outline.set_visible(False);cb.ax.minorticks_off()
 fig.text(.55,.134,'Share of arrivals per 2.5° grid cell   /   Log scale',size=11,color='#193247')
 fig.text(.035,.045,'NOAA PSL NCEP–NCAR Reanalysis 1  /  Natural Earth     •     Long paths are sensitive to wind resolution. Endpoints do not establish where air last contacted the surface.',size=10,color='#405465')
 fig.savefig('origins.png',dpi=150)
if __name__=='__main__':maps()
