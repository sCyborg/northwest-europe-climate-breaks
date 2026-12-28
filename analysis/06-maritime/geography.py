import numpy as np,shapefile,glob,csv,shapely as sh,pyproj,json
from shapely.ops import transform
from shapely.geometry import shape,box
def reader(p):return shapefile.Reader(glob.glob('*'+p+'*.zip')[0])
def load(p):
 with open(p,encoding='utf8') as f:return list(csv.DictReader(f))
stations=load('stations.csv')
inv={l[:11]:list(map(float,l[11:37].split())) for l in open('inventory.txt',encoding='latin1')}
nl=dict(zip('235 240 260 270 280 310 370 380'.split(),'NLM00006235 NLE00102114 NLM00006260 NLE00102457 NLM00006280 NLM00006310 NLE00102092 NLM00006380'.split()))
bounds=(-45,26,75,82)
marine={r.record[1]:sh.make_valid(shape(r.shape.__geo_interface__)) for r in reader('marine').iterShapeRecords() if r.record[1] in ('North Sea','North Atlantic Ocean')}
coast=sh.intersection(sh.multilinestrings([l for r in reader('coastline').iterShapes(bbox=bounds) for l in sh.get_parts(shape(r.__geo_interface__))]),box(*bounds))
def xyz(c):
 lon,lat=np.radians(c).T
 return np.c_[np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]
def coords(a):return sh.get_coordinates(sh.segmentize(a,0.015))
def distance(line):
 a=xyz(coords(line))
 return np.array([2*6371*np.arcsin(np.sqrt(np.min(np.sum((a-v)**2,axis=1)))/2) for v in xyz(ll)])
ll=np.array([inv[nl.get(r['id'],r['id'])] for r in stations])[:,[1,0]]
D={}
for name,m in marine.items():
 c=sh.intersection(coast,m.buffer(.06))
 print(name,c.length,sh.bounds(c))
 D[name]=distance(c)
 if name=='North Sea':np.save('shore.npy',coords(c))
D['any']=distance(coast)
proj=pyproj.Transformer.from_crs(4326,3035,always_xy=True).transform
def project(x,y):return np.array(proj(x,y))/1000
paths=[]
for r in reader('countries').iterShapes(bbox=bounds):
 for p in sh.get_parts(sh.make_valid(shape(r.__geo_interface__)).intersection(box(*bounds))):
  if p.area>.007:
   paths.append(project(*p.exterior.xy).T.round(1).tolist())
json.dump(paths,open('land.json','w'))
with open('geo.csv','w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow('id lat lon elevation north_km atlantic_km coast_km X Y'.split())
 for i,r in enumerate(stations):
  w.writerow([r['id'],*inv[nl.get(r['id'],r['id'])],*[round(v[i],1) for v in (D["North Sea"],D["North Atlantic Ocean"],D["any"])],*project(*ll[i])])
