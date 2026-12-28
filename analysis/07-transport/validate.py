from analyze import *
from compile_data import read
result=[]
for year in range(1961,2026):
 if Path(f'calc/{year}-8.npz').exists():
  a,b=[read(year,k)['sums'].sum(0)[:,2] for k in [4,8]]
  for r,u,v in zip(st,a,b):
   result.append([year,r['id'],100*u[0]/u[9],100*v[0]/v[9],u[1]/u[9],v[1]/v[9]])
write('stepcheck','year id pct90 pct45 h90 h45',result)
q=np.array([r[2:] for r in result])
print(len(q),np.percentile(abs(q[:,0]-q[:,1]),[50,95,100]))
vals=[]
for f in Path('.').glob('validation*.csv'):
 with open(f) as stream:vals.extend(list(csv.reader(stream))[1:])
write('windcheck','id date observed modelled abs_angle_deg',vals)
print(len(vals),np.percentile([float(r[-1]) for r in vals],[50,90]))
