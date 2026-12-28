import concurrent.futures as cf,subprocess,pathlib,time,sys
def fetch(key):
 s,y,v=key;name=('six.' if s else '')+v+'.'+str(y)+'.nc'
 path=pathlib.Path(name)
 if path.exists():return True
 url='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis'+('' if s else '.dailyavgs')+('/surface/' if v=='pres.sfc' else '/pressure/')+v+'.'+str(y)+'.nc'
 temp=name+'.partial'
 r=subprocess.run(['curl','-fsSL','--max-time','260',url,'-o',temp,'-w','%{http_code}'],capture_output=True)
 if r.returncode==0 and pathlib.Path(temp).stat().st_size>1000000:
  pathlib.Path(temp).rename(name);return True
 with open('failures.txt','a') as f:f.write(name+' '+str(r.stderr[:100])+'\n')
 return False
fields=['uwnd','vwnd','omega','air','pres.sfc']
keys=[(False,y,v) for y in range(1960,2026) for v in fields]
keys[10:10]=[(True,1961,v) for v in fields]
for i in range(5):
 with cf.ThreadPoolExecutor(12 if i==0 else 6) as pool:
  keys=[k for k,ok in zip(keys,pool.map(fetch,keys)) if not ok]
 if not keys:break
print(keys)
