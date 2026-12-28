import numpy as np, netCDF4 as nc, json, calendar, csv, zipfile
from pathlib import Path
from collections import defaultdict
months=np.arange(1960*12+11,2026*12)
days=np.array([calendar.monthrange(i//12,i%12+1)[1] for i in months])
out={}
def add(name,v):
 assert len(v)==len(months)
 out[name]=v
for f in Path('.').glob('*.ascii'):
 vals={(int(y)*12+int(m)-1):v for y,m,v in np.loadtxt(f)}
 add('NAO' if 'nao' in f.name else 'AO',[vals[i] for i in months])
for f in Path('.').glob('*.nc'):
 with nc.Dataset(f) as d:
  t=d['time'];tm=nc.num2date(t[:],t.units)
  ii=np.array([j.year*12+j.month-1 for j in tm])
  var=f.name.split('.')[0];print(var,tm[-1],d[var].units)
  lat=d['lat'][:].data;lon=(d['lon'][:].data+180)%360-180
  boxes={'Europe':(36,70,-10,30),'NW Europe':(48,56,-5,15)}
  if var=='sst':boxes={'Atlantic':(0,60,-80,0),'NE Atlantic':(45,65,-35,-5),'North Sea':(52,60,0,8),'North Sea core':(54,58,0,6)}
  if var=='slp':boxes.update({'Iceland':(60,70,-30,-10),'Azores':(32,42,-35,-15)})
  loc=np.where((ii>=months[0])&(ii<=months[-1]))[0]; assert np.array_equal(ii[loc],months[:len(loc)]); field=d[var][loc[0]:loc[-1]+1,:,:]
  for label,(s,n,w,e) in boxes.items():
   I=np.where((lat>=s)&(lat<=n))[0];J=np.where((lon>=w)&(lon<=e))[0]
   a=field[:,I,:][:,:,J].astype(float)
   weights=np.broadcast_to(np.cos(np.deg2rad(lat[I]))[:,None],a.shape[1:])
   mask=np.ma.getmaskarray(a).any(0)
   v=np.average(a.data[:,~mask],axis=1,weights=weights[~mask])
   if d[var].units=='Pa':v/=100
   print(label,len(v),sum((~mask).flat),v.mean())
   add(var+' '+label,np.array([*v,*([np.nan]*(len(months)-len(v)))]))
if 'slp Azores' in out:add('Pressure gradient',out['slp Azores']-out['slp Iceland'])
def monthmean(v):return np.add.reduceat(v,np.r_[0,days.cumsum()[:-1]])/days
for f in sorted(Path('.').glob('*.json')):
 if f.stat().st_size<10000:continue
 j=json.load(open(f));a=j['daily'];name='Central NL' if f.stem=='sample' else f.stem
 assert np.array_equal(a['time'],np.arange('1960-12-01','2026-01-01',dtype='datetime64[D]').astype(str))
 print(name,j['latitude'],j['longitude'])
 for k,v in zip(['MSLP','Wind','Direction','Solar','Sun','Soil'],list(a)[1:]):
  if k!='Direction':add('ERA5 '+k+' '+name,monthmean(np.array(a[v],float)/(3600 if k=='Sun' else 1)))
for sid in '235 240 260 270 280 310 370 380'.split():
 z=zipfile.ZipFile('../eurobreaks/etmgeg_'+sid+'.zip')
 r=[l.split(',') for l in z.read(z.namelist()[0]).decode('latin1').splitlines() if l.strip().startswith(sid+',') and 19601201<=int(l.split(',')[1])<=20251231]
 assert len(r)==sum(days)
 for k,col in [('Sun',18),('Solar',20)]:
  v=np.array([max(0,int(l[col])) if l[col].strip() else np.nan for l in r])
  add('KNMI '+k+' '+sid,monthmean(v/(10 if k=='Sun' else 100)))
for k in ['Sun','Solar']:
 a=[v for n,v in out.items() if n.startswith('KNMI '+k) and np.isfinite(v).all()]
 print(k,len(a))
 if a:add('KNMI '+k+' mean',np.mean(a,0))
with open('physics-monthly.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['series']+[f'{i//12}-{i%12+1:02}' for i in months])
 for k in sorted(out):w.writerow([k,*out[k]])
