from analyze import *
import base64
labels=['Arctic and Greenland','Labrador and W Atlantic','Subtropical Atlantic and Azores','Northeastern Atlantic','Scandinavia and Baltic','Eastern European land','Mediterranean and S Europe','North Sea','W and central Europe','North America','Other Eurasian land','Other']
def create():
 vals=[];breaks=[]
 for s in periods:
  z=np.load(s+'.npz');a=z['values'].astype(float);obs=z['observed']
  air=np.concatenate([obs[:,groups['NL']].mean(1,keepdims=True),obs.mean(1,keepdims=True),obs],1)
  A=np.concatenate([a[:,:,groups['NL']].mean(2,keepdims=True),a.mean(2,keepdims=True),a],2)
  u=A[:,:,:,:,[1,3,4,5,6,0,0,7,9,2,*range(16,28)]].copy()
  u[...,6]=air[:,None,:,None]
  u[...,8]*=100;u[...,10:]*=100
  assert abs(u[...,5]-u[...,9]-u[...,1]-u[...,3]-u[...,4]).max()<.001
  breaks.append(scan(u[...,:9]))
  u[...,7]/=10
  assert abs(u).max()<327
  vals.append(np.rint(100*u).astype('<i2'))
 raw=np.stack(vals).transpose(3,0,2,4,5,1)
 B=np.stack(breaks).transpose(2,0,1,3,4).reshape(-1,9)
 B=[[[int(d) for d in v.split()] for v in row] for row in B]
 loc=['Netherlands · 8 stations','Europe · all 162']+[r['country']+' · '+r['station'].rstrip(' *') for r in st]
 check=load('validation');checks=[]
 for l in [925,850]:
  tmp=[]
  for h in horizons:
   Y=[r for r in check if int(r['level'])==l and int(r['days'])==h]
   tmp.append([round(100*np.mean([float(r['same_region']) for r in Y])),round(np.median([float(r['median_km']) for r in Y]))])
  checks.append(tmp)
 out=Path('template.html').read_text(encoding='utf8')
 for key,v in [('LOC_JSON',loc),('REG_JSON',labels),('CHECK_JSON',checks),('BREAK_JSON',B)]:
  out=out.replace(key,json.dumps(v,separators=(',',':')))
 out=out.replace('ARRAY_DATA',base64.b64encode(raw.tobytes()).decode())
 Path('Origins.html').write_text(out,encoding='utf8')
if __name__=='__main__':create()
