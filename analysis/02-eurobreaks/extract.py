import numpy as np, calendar,zipfile,csv
from pathlib import Path
from collections import Counter,defaultdict
def write(name,header,rows):
 with open(name+'.csv','w',newline='',encoding='utf8') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
countries='AL AU BE BK BU BY DA EI EN EZ FI FR GM GR HR HU IC IT LG LH LO LS LU MD MK MJ NL NO PL PO RI RO SI SP SW SZ UK UP BO RS'.split()
meta={}
data={}
for src in ['qcf','qcu']:
 inv=next(Path('.').glob('ghcn*/*.'+src+'.inv'))
 print(inv)
 for l in inv.read_text(encoding='latin1').splitlines():
  sid=l[:11];lat,lon=map(float,l[11:30].split())
  if sid[:2] in countries and 35<=lat<=72 and -25<=lon<=40:
   meta[sid]=(sid[:2],l[38:].strip(),lat,lon)
 with inv.with_suffix('.dat').open('rb') as f:
  for line in f:
   sid=line[:11].decode()
   if sid not in meta:continue
   yr=int(line[11:15])
   if not 1900<=yr<=2025:continue
   a=data.setdefault((src,sid),{})
   for m in range(12):
    pos=19+m*8
    val=int(line[pos:pos+5])
    if val!=-9999 and line[pos+6]==32:a[yr*12+m]=val/100
for file in sorted(Path('.').glob('etmgeg*.zip')):
 sid=file.stem[-3:]
 z=zipfile.ZipFile(file)
 r=defaultdict(list)
 for l in z.read(z.namelist()[0]).decode('latin1').splitlines():
  v=l.split(',')
  if v[0].strip()!=sid or len(v)<12 or not v[11].strip():continue
  t=int(v[1])
  if t<=20251231:r[t//100].append(int(v[11])/10)
 data['KNMI',sid]={y*12+m-1:np.mean(vals) for ym,vals in r.items() for y,m in [divmod(ym,100)] if len(vals)==calendar.monthrange(y,m)[1]}
 meta[sid]=('NL',{'235':'De Kooy','240':'Schiphol','260':'De Bilt','270':'Leeuwarden','280':'Eelde','290':'Twenthe','310':'Vlissingen','330':'Hoek van Holland','344':'Rotterdam','370':'Eindhoven','380':'Maastricht'}[sid],'','')
def full(a,start):return all(i in a for i in range(start*12-1,2026*12))
keep=[]
for (src,sid),a in data.items():
 if src=='KNMI' or full(a,1961) or (src=='qcu' and full(data.get(('qcf',sid),{}),1961)):
  keep.append((src,sid))
  if src=='KNMI' or sid.startswith('NL'):print(src,sid,meta[sid][1],max(i for i in range(1899*12,2026*12) if i not in a)//12)
print(Counter(meta[s][0] for t,s in keep if t=='qcf'))
write('monthly','source id country name latitude longitude year month C',([t,s,*meta[s],i//12,i%12+1,round(v,6)] for t,s in keep for i,v in sorted(data[t,s].items())))
