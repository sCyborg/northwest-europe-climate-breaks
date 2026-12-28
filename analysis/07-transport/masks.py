import numpy as np,shapely as sh,shapefile,glob,netCDF4 as nc
from shapely.geometry import shape,box
def reader(s):return shapefile.Reader(glob.glob('ne_*'+s+'.zip')[0])
# 0.025 degree mask. Water=0 land=1 North Sea=2.
mask=np.zeros((3600,14400),np.uint8)
def fill(g,v):
 g=sh.make_valid(g) if not g.is_valid else g
 for a in sh.get_parts(g.intersection(box(-180,0,180,90))):
  if a.area==0:continue
  x,y,b,c=a.bounds
  l,r=max(0,int(40*(x+180))),min(14400,int(40*(b+180))+1)
  u,w=max(0,int(40*y)),min(3600,int(40*c)+1)
  sh.prepare(a)
  for start in range(u,w,64):
   end=min(w,start+64)
   m=sh.contains_xy(a,((np.arange(l,r)+.5)/40-180)[None,:],((np.arange(start,end)+.5)/40)[:,None])
   mask[start:end,l:r][m]=v
for a in reader('marine_polys').iterShapeRecords():
 if a.record[1]=='North Sea':fill(shape(a.shape.__geo_interface__),2)
for a in reader('land').iterShapes():
 for p in sh.get_parts(shape(a.__geo_interface__)):
  if p.bounds[3]>0:fill(p,1)
assert mask[2200,7280]==2 and mask[2084,7407]==1
np.save('mask',mask)
with nc.Dataset('../physics/sst.mnmean.nc') as d:
 t=d['time'];times=nc.num2date(t[:],t.units)
 I=next(i for i,z in enumerate(times) if z.year==1960 and z.month==11)
 a=d['sst'][I:I+782,:45,:].filled(np.nan)
 assert a.shape==(782,45,180)
 # nearest valid ERSST cell to each 0.1-degree point within North Sea
 ii,jj=np.where(np.isfinite(a).all(0)); yy=88-ii*2;xx=(jj*2+180)%360-180
 take=(xx>=-12)&(xx<=18)&(yy>=44)&(yy<=68)
 ii,jj,yy,xx=[q[take] for q in (ii,jj,yy,xx)]
 y,x=np.mgrid[50.05:61:0.1,-4.95:10:0.1]
 nearest=np.argmin(((x[:,:,None]-xx)*np.cos(np.radians(y[:,:,None])))**2+(y[:,:,None]-yy)**2,axis=-1)
 sst=a[:,ii[nearest],jj[nearest]]
 np.save('north',sst)
 print(sst.shape,np.sum(mask==2))
 np.save('allwater',a)
 valid=np.isfinite(a).all(0)
 lat,lon=np.mgrid[.125:90:.25,-179.875:180:.25]
 best=np.full_like(lat,3.0**2);lookup=np.full(lat.shape,-1,np.int32)
 for di in range(-2,3):
  for dj in range(-6,7):
   i=np.clip(np.rint((88-lat)/2).astype(int)+di,0,44)
   j=(np.rint(lon/2).astype(int)+dj)%180
   ds=(88-2*i-lat)**2+(((j*2-lon+180)%360-180)*np.cos(np.radians(lat)))**2
   take=(ds<best)&valid[i,j]
   best[take]=ds[take];lookup[take]=(180*i+j)[take]
 np.save('lookup',lookup)
