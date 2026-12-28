import concurrent.futures as cf,subprocess,pathlib,time
def fetch(id):
 f=pathlib.Path(id+'.nc')
 if f.exists() and f.stat().st_size>10000000:return
 url='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/'+id[0]+'wnd.10m.gauss.'+id[1:]+'.nc'
 r=subprocess.run(['curl','-fsSL','--max-time','210','--retry','1',url,'-o',id+'.partial','-w','%{http_code}'],capture_output=True)
 if r.returncode==0:pathlib.Path(id+'.partial').rename(f)
 print(id,r.stdout,r.stderr[:90],flush=True)
with cf.ThreadPoolExecutor(8) as pool:list(pool.map(fetch,[c+str(y) for y in range(1960,2026) for c in 'uv']))
