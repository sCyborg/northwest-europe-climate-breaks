import pathlib,subprocess,sys,concurrent.futures as cf,re
def get(id):
 f=pathlib.Path(id+'.nc')
 if f.exists():return
 url='https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/'+id[0]+'wnd.10m.gauss.'+id[1:]+'.nc'
 def part(a):
  if f.exists():return
  name=id+'.'+str(a)
  r=subprocess.run(['curl','-fsSL','--max-time','110','--retry','1','-D',name+'.hdr','--range',str(a)+'-'+str(a+9999999),url,'-o',name+'.chunk'])
  if r.returncode:return
  m=re.search(r'content-range: bytes (\d+)-(\d+)/(\d+)',pathlib.Path(name+'.hdr').read_text(),re.I)
  if m and int(m[1])==a and int(m[2])+1-a==pathlib.Path(name+'.chunk').stat().st_size:return int(m[3])
 n=part(0)
 if not n:return
 with cf.ThreadPoolExecutor(3) as pool:
  result=list(pool.map(part,range(10000000,n,10000000)))
 if not f.exists() and all(v==n for v in result):
  tmp=pathlib.Path(id+'.assembled')
  with tmp.open('wb') as out:
   for a in range(0,n,10000000):out.write(pathlib.Path(id+'.'+str(a)+'.chunk').read_bytes())
  assert tmp.stat().st_size==n
  if not f.exists():tmp.rename(f)
  print(id,n,flush=True)
with cf.ThreadPoolExecutor(2) as pool:list(pool.map(get,sys.argv[1:]))
