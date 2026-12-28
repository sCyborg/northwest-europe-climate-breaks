"""Produce compact, explicitly typed static browser payloads from reviewed derived results."""
import argparse, base64, csv, hashlib, json, math, re
from collections import defaultdict
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'web-data'
SEASONS=['Annual','Winter','Spring','Summer','Autumn']
YEARS=list(range(1961,2026))
REGIONS=['Arctic_Greenland','Labrador_W_Atlantic','Subtropical_Azores','NE_Atlantic','Scandinavia_Baltic','Eastern_Europe','Mediterranean_S_Europe','North_Sea','W_Central_Europe','N_America','Eurasia','Other']
METRICS=['arrival_C','source_C','source_normal_C','source_anomaly_C','change_C','dry_C','remainder_C','source_pressure','latitude','low_fraction','ground_fraction','top_fraction','arrival_pressure','arrival_theta','source_theta','theta_change']+REGIONS+['observed']
SCALES=[100]*7+[10,100,10000,10000,10000,10,10,10,100]+[10000]*12+[100]
ORIGIN_UNITS=['degC']*7+['hPa','degrees_north','fraction','fraction','fraction','hPa','K','K','K']+['fraction']*12+['degC']
TEXT={'id','country','station','name','source','series','period','season','metric','group','area','region','model','validation','feature','test'}
BREAK={'breaks','raw_breaks','residual_breaks','air_breaks','hit_breaks','hours_breaks','final_land_breaks','thermal_breaks','level_breaks'}
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def write(path,obj):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n',encoding='utf8')
 return {'path':path,'bytes':p.stat().st_size,'sha256':digest(p)}
def read(stage,name):
 p=ROOT/'analysis'/stage/'results'/name
 with p.open(encoding='utf-8-sig',newline='') as f:
  rows=csv.reader(f); columns=next(rows); records=list(rows)
 if not all(len(r)==len(columns) for r in records):raise ValueError(f'nonrectangular {stage}/{name}')
 return p,columns,records
def typ(v,k,breaks):
 if k in breaks:
  if not v.strip():return []
  words=v.strip().split()
  if not all(re.fullmatch(r'\d{4}',x) for x in words):raise ValueError((k,v))
  return list(map(int,words))
 if v.strip().lower() in {'','na','nan','n/a','none','null'}:return None
 if k in TEXT:return v
 try:
  f=float(v)
  if not math.isfinite(f): return None
  return int(f) if re.fullmatch(r'-?\d+',v.strip()) else round(f,6)
 except ValueError:return v
def units(k):
 if k in {'longitude','lon'}:return 'degrees_east'
 if k in {'latitude','lat'}:return 'degrees_north'
 if k in {'north_km','coast_km','atlantic_km','median_km'} or k.endswith('_km'):return 'km'
 if k in {'elevation'}:return 'm'
 if k in {'NS_SST_C','route_SST_C','actual','predicted','residual','observed','arrival_C','source_C','source_normal_C','source_anomaly_C','change_C','dry_C','remainder_C','T_before','T_after','change_before','change_after','remainder_before','remainder_after','delta_source','between_regions','within_regions','base','ns','all_paths','frozen','blocked','wind_trend','wind_trend_sea','delta1988','delta1999','delta2014'} or k.endswith('_C') or 'RMSE' in k or k in {'MAE','bias','bias_actual_minus_prediction','daily_T_MAE','station_mean_MAE','daily_minus_six_meanbias'}:return 'degC'
 if k in {'NS_hours_if_hit','land_since_NS_h','final_land_h','all_land_h','age_since_NS_h','NS_h_per_arrival'}:return 'hours'
 if k=='hit_pct':return 'percent'
 if k in REGIONS or k.endswith('_fraction') or k.startswith('share_') or k in {'same_region','TV_distance','total_variation','low_before','low_after'}:return 'fraction'
 if 'pressure' in k.lower():return 'hPa'
 if k in {'arrival_theta','source_theta','theta_change'}:return 'K'
 if k in {'year','start','boundary','peak','strongest','train_through','earliest_eligible','trained_through'}:return 'year'
 if k=='days':return 'days'
 if k=='level':return 'terrain-relative pressure label (925=92.5%,850=85% of local surface pressure)'
 if 'R2' in k or 'r2' in k or k in {'SST_gain','SST_gain_given_Atlantic','frozen_gain_vs_wind','p_dates','p_search','p_step_null','p_family','r_changes','median_station_r','physics_leads_1y','temperature_leads_1y','station_mean_T_corr'}:return 'dimensionless'
 if k in {'n_before','n_after','hits','arrivals','cells','N'}:return 'count'
 if k in BREAK:return 'first years of new mean segment'
 return None
def table(stage,name,key=None,extra_breaks=(),origin_breaks=False):
 p,cols,rows=read(stage,name)
 b=BREAK|set(extra_breaks)
 if origin_breaks:b|=set(METRICS)|{'observed'}
 conv=[[typ(v,k,b) for k,v in zip(cols,r)] for r in rows]
 dest=f'tables/{key or stage+"-"+name[:-4]}.json'
 info=write(dest,{'columns':cols,'rows':conv})
 info.update({'rows':len(conv),'columns':cols,'units':{k:units(k) for k in cols if units(k)},'break_columns':[k for k in cols if k in b],'source_table':f'analysis/{stage}/results/{name}','source_sha256':digest(p)})
 return info
def chunks(stage,name,category,ids):
 p,cols,rows=read(stage,name); idx=cols.index('id');by=defaultdict(list)
 for r in rows:by[r[idx]].append([typ(v,k,BREAK) for k,v in zip(cols,r)])
 assert set(by)==set(ids)
 assert all(len(v)==325 for v in by.values()),(category,{k:len(v) for k,v in by.items()})
 return {'columns':cols,'units':{k:units(k) for k in cols if units(k)},'rows_per_station':325,'source_table':f'analysis/{stage}/results/{name}','source_sha256':digest(p),'files':{i:write(f'{category}/{i}.json',{'columns':cols,'rows':by[i]}) for i in ids}}
def origins_chunks(npz_dir,ids):
 # Original published explorer used int16 + axis scales. Retain all 29
 # fields and all 65 years in small per-site binary chunks inside JSON.
 arrays=[];obslist=[];sources={}
 for season in SEASONS:
  p=npz_dir/(season+'.npz'); z=np.load(p,allow_pickle=False)
  a=z['values'];obs=z['observed']
  assert a.shape==(65,2,162,4,28) and obs.shape==(65,162)
  assert np.isfinite(a).all() and np.isfinite(obs).all()
  assert np.max(np.abs(a[...,0]-a[...,1]-a[...,4]))<1e-4
  assert np.max(np.abs(a[...,16:].sum(-1)-1))<1e-4
  arrays.append(a);obslist.append(obs);sources[season]=digest(p)
 a=np.stack(arrays) # season,year,level,station,horizon,metric
 o=np.stack(obslist)
 scale=np.array(SCALES,dtype=float)
 files={}
 for j,i in enumerate(ids):
  z=a[:,:,:,j,:,:].transpose(0,2,3,4,1) # season,level,horizon,metric,year
  ob=np.broadcast_to(o[:,:,j][:,None,None,None,:],(5,2,4,1,65))
  z=np.concatenate((z,ob),axis=3)
  n=np.rint(z*scale[None,None,None,:,None])
  assert np.max(np.abs(n))<32768,(i,float(np.max(np.abs(n))))
  q=n.astype('<i2')
  # Validate actual rounding and axis order transparently.
  assert np.max(np.abs(q.astype(float)/scale[None,None,None,:,None]-z)-.5/scale[None,None,None,:,None])<1e-10
  files[i]=write(f'origins-series/{i}.json',{'data':base64.b64encode(q.tobytes(order='C')).decode('ascii')})
 return {'format':'base64 little-endian signed int16, C order; actual = code / metric.scales','axes':['season','release_level','lookback_days','metric','year'],'shape':[5,2,4,29,65],'seasons':SEASONS,'release_levels':[925,850],'lookback_days':[5,7,14,30],'years':YEARS,'metrics':[{'name':n,'unit':u,'scale':s,'display_precision':1/s} for n,u,s in zip(METRICS,ORIGIN_UNITS,SCALES)],'missing_value_code':-32768,'source_npz_sha256':sources,'files':files}
def main():
 arg=argparse.ArgumentParser();arg.add_argument('--origin-series-dir',type=Path,required=True,help='Directory containing five exact derived season NPZ files, e.g. from frozen replay; no raw data access');args=arg.parse_args()
 _,sc,sr=read('06-maritime','stations.csv')
 ids=[r[sc.index('id')] for r in sr]
 assert len(ids)==len(set(ids))==162
 tables={}
 jobs={
  'knmi-annual':('01-knmi','annual.csv'),
  'stations':('02-eurobreaks','stations.csv'),
  'station-break-sensitivity':('02-eurobreaks','results.csv'),
  'physical-breaks':('03-physics','results.csv'),
  'physical-correlations':('03-physics','correlations.csv'),
  'model-metrics':('04-residuals','metrics.csv'),
  'model-breaks':('04-residuals','breaks.csv'),
  'model-cutoffs':('04-residuals','cutoffs.csv'),
  'model-predictions':('04-residuals','predictions.csv'),
  'structural-tests':('05-structural','tests.csv'),
  'structural-windows':('05-structural','windows.csv'),
  'station-geo':('06-maritime','geo.csv'),
  'maritime-results':('06-maritime','results.csv'),
  'maritime-overlap':('06-maritime','overlap.csv'),
  'transport-stations':('07-transport','station_results.csv'),
  'transport-regional':('07-transport','regional.csv'),
  'transport-sensitivity':('07-transport','sensitivity.csv'),
  'transport-transfer':('07-transport','transfer.csv'),
  'transport-alignment':('07-transport','alignment.csv'),
  'origins-station-breaks':('08-origins','station_breaks.csv'),
  'origins-station-means':('08-origins','station_means.csv'),
  'origins-regional-history':('08-origins','regional_history.csv'),
  'origins-regional-breaks':('08-origins','regional_breaks.csv'),
  'origins-decade-differences':('08-origins','decade_differences.csv'),
  'origins-mix':('08-origins','mix.csv'),
  'origins-source-regions':('08-origins','source_regions.csv'),
  'origins-fixed-history':('08-origins','fixed_history.csv'),
  'origins-fixed-breaks':('08-origins','fixed_breaks.csv'),
  'origins-search-tests':('08-origins','search_tests.csv'),
  'origins-trend-check':('08-origins','trend_check.csv'),
  'origins-validation':('08-origins','validation.csv')
 }
 for key,(stage,name) in jobs.items():
  extra=[]
  if key=='stations':extra=['annual','winter','spring','summer','autumn']
  if key=='maritime-overlap':extra=['observed','maritime','wind_trend','wind_trend_sea']
  tables[key]=table(stage,name,key,extra,key in {'origins-station-breaks','origins-regional-breaks'})
 assert tables['stations']['rows']==tables['station-geo']['rows']==162
 assert tables['maritime-results']['rows']==tables['transport-stations']['rows']==810
 assert tables['origins-station-breaks']['rows']==tables['origins-station-means']['rows']==6480
 manifest={'schema_version':1,'release':'research-2026-12-28','publication_status':'Derived-only research release; source-specific rights reviewed. Six bulk source byte identities disputed; derived results unchanged. Original GHCN-M monthly station records withheld.','attribution_notice':'sources.html','station_count':162,'netherlands_count':8,'countries':30,'station_analysis_years':YEARS,'de_bilt_years':[1901,2025],'seasons':SEASONS,'winter_year':'January year (previous December)','break_semantics':'First year of new mean level; []=no selected break for evaluated series, null=missing/undefined; exploratory BIC fits, not physical causal regime dates.','display_precision':'Browser JSON rounds float values to six decimal places; origins packed series quantization is explicitly per metric. Scientific CSVs retain original precision.','missing_semantics':'null is absent/undefined, not zero; conditional marine metrics may be undefined without contact.','reconstruction_semantics':'Contemporaneous observations; blocked retrospective reconstruction can use future folds, frozen trains 1961-85 and tests 1986-2025; not weather forecasts.','tables':tables,'station_series':{'maritime':chunks('06-maritime','predictions.csv','maritime-series',ids),'transport':chunks('07-transport','seasonal_history.csv','transport-series',ids),'origins':origins_chunks(args.origin_series_dir,ids)}}
 write('manifest.json',manifest)
 files=list(OUT.rglob('*.json'))
 print('validated',len(files),'payload files',sum(p.stat().st_size for p in files),'bytes; 162 stations; 810 station-period rows; 6480 origins station configuration rows')
if __name__=='__main__':main()

