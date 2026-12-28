import pathlib,subprocess,sys,concurrent.futures as cf
def retry(id):
 p=pathlib.Path(id+'.nc')
 for host in ['https://psl.noaa.gov/thredds/fileServer/Datasets/','https://downloads.psl.noaa.gov/Datasets/']:
  if p.exists():return
  url=host+'ncep.reanalysis/surface_gauss/'+id[0]+'wnd.10m.gauss.'+id[1:]+'.nc'
  r=subprocess.run(['curl','-fsSL','--max-time','140',url,'-o',id+'.retry','-w','%{http_code}'],capture_output=True)
  print(id,r.stdout,r.stderr[:90],flush=True)
  if r.returncode==0 and not p.exists():pathlib.Path(id+'.retry').rename(p)
with cf.ThreadPoolExecutor(3) as pool:list(pool.map(retry,sys.argv[1:]))
