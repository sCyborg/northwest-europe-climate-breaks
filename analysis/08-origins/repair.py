import concurrent.futures as cf,subprocess,pathlib,time
def fetch(name):
 path=pathlib.Path(name)
 if path.exists():return
 url='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis'+('' if name.startswith('six.') else '.dailyavgs')+('/surface/' if 'pres.sfc' in name else '/pressure/')+name.removeprefix('six.')
 temp=pathlib.Path(name+'.retry')
 r=subprocess.run(['curl','-fsSL','--max-time','260',url,'-o',str(temp)],capture_output=True)
 if r.returncode==0 and temp.stat().st_size>1000000 and not path.exists():temp.rename(path)
attempt={}
for round_ in range(160):
 missed=set(l.split()[0] for l in pathlib.Path('failures.txt').read_text().splitlines() if l.strip())
 todo=[n for n in sorted(missed) if not pathlib.Path(n).exists() and attempt.get(n,0)<2]
 if todo:
  with cf.ThreadPoolExecutor(3) as pool:list(pool.map(fetch,todo))
  for k in todo:attempt[k]=attempt.get(k,0)+1
 if len(list(pathlib.Path('.').glob('*.nc')))>=335:break
 time.sleep(14)
