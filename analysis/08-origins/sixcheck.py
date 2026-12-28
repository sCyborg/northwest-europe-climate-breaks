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
 with open('checkfailures.txt','a') as f:f.write(name+' '+str(r.stderr[:100])+'\n')
 return False
fields=['uwnd','vwnd','omega','air','pres.sfc']
keys=[(True,y,v) for y in [2025,1988,1999,2014] for v in fields]

for i in range(3):
 with cf.ThreadPoolExecutor(2) as pool:
  keys=[k for k,ok in zip(keys,pool.map(fetch,keys)) if not ok]
 if not keys:break
print(keys)
