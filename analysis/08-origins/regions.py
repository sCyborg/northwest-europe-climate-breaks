from base import *
from pathlib import Path
import shapefile,glob,shapely
from shapely.geometry import shape
mask=np.load('mask.npy',mmap_mode='r')
green=next(shape(r.shape.__geo_interface__) for r in shapefile.Reader(glob.glob('ne_*.zip')[0]).iterShapeRecords() if 'Greenland' in str(r.record))
shapely.prepare(green)
names=['Arctic_Greenland','Labrador_W_Atlantic','Subtropical_Azores','NE_Atlantic','Scandinavia_Baltic','Eastern_Europe','Mediterranean_S_Europe','North_Sea','W_Central_Europe','N_America','Eurasia','Other']
def classify(x,y):
 ix=(np.floor((x+180)*40).astype(int))%14400;iy=np.clip(np.floor(y*40).astype(int),0,3599)
 m=mask[iy,ix]
 ocean=m==0
 def box(w,e,s,n):return (x>=w)&(x<e)&(y>=s)&(y<n)
 return np.select([(y>=66.5)|shapely.contains_xy(green,x,y),m==2,box(4,32,55,66.5),box(19,45,45,66.5)&(m==1),box(-10,40,30,45),box(-80,-35,40,66.5)&ocean,box(-80,-10,20,40)&ocean,box(-35,-5,40,66.5)&ocean,box(-12,19,45,66.5),box(-170,-50,20,66.5)&(m==1),box(32,180,25,66.5)&(m==1)],[0,7,4,5,6,1,2,3,8,9,10],default=11)
def endpoints(y):
 a=np.load('endpoints/'+str(y)+'.npy',mmap_mode='r')
 return a[:,:,:,:2],a[:,:,:,2:].reshape(*a.shape[:3],4,7)
def angle(x,y):
 l,b=x[...,0],x[...,1];u,v=y[...,0],y[...,1]
 return 6371*2*np.arcsin(np.sqrt(np.clip(np.sin(np.radians(b-v)/2)**2+np.cos(np.radians(b))*np.cos(np.radians(v))*np.sin(np.radians(l-u)/2)**2,0,1)))
if __name__=='__main__':
 a,b=[endpoints(y)[1][-335:].astype(float) for y in [1961,'six1961']]
 dist=angle(a,b);ca=classify(a[...,0],a[...,1]);cb=classify(b[...,0],b[...,1])
 out=[]
 for k,h in enumerate([5,7,14,30]):
  for j,lev in enumerate([925,850]):
   i=np.s_[:,j,:,k]
   freq=lambda c:np.stack([(c[i]==n).mean(0) for n in range(len(names))])
   out.append([h,lev,np.median(dist[i]),(ca[i]==cb[i]).mean(),np.abs(freq(ca)-freq(cb)).sum(0).mean()/2,np.mean(np.abs(a[i][...,3]-b[i][...,3])),np.corrcoef(a[i][...,3].mean(0),b[i][...,3].mean(0))[0,1]])
   print(np.round(out[-1],3))
 write('wind_resolution','days level median_km same_region TV_distance daily_T_MAE station_mean_T_corr',out)
