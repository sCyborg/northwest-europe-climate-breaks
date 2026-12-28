from analyze import *
from trajectories import load as wind
def test(year):
 positions=np.flatnonzero(countries=='Netherlands')
 rows=[]
 for c in 'uv':
  a,l=wind(c,year,slice(None))
  # Trapezoidal 00 UTC to 00 UTC approximated through penultimate day
  for i in positions:
   iy=np.searchsorted(-l,-lat[i])-1;ix=int(lon[i]/1.875)
   x=lon[i]/1.875-ix;y=(lat[i]-l[iy])/(l[iy+1]-l[iy])
   r=(a[:,iy,ix]*(1-x)+a[:,iy,ix+1]*x)*(1-y)+(a[:,iy+1,ix]*(1-x)+a[:,iy+1,ix+1]*x)*y
   rows.append((r[:-4:4]+2*r[1:-4:4]+2*r[2:-4:4]+2*r[3:-4:4]+r[4::4])/8)
 u,v=np.split(np.array(rows),2)
 for j,i in enumerate(positions):
  sid=st[i]['id']
  z=zipfile.ZipFile('../eurobreaks/etmgeg_'+sid+'.zip')
  rec={r[1]:(float(r[2]),float(r[3])/10) for line in z.read(z.namelist()[0]).decode('latin1').splitlines() if line.strip().startswith(sid+','+str(year)) for r in [line.split(',')] if r[2].strip() and r[3].strip()}
  for k in range(u.shape[1]):
   date=str(np.datetime64(str(year)+'-01-01') + np.timedelta64(k,'D')).replace('-','')
   if date not in rec:continue
   obs,speed=rec[date]
   if speed<2 or obs==0:continue
   direction=np.degrees(np.arctan2(-u[j,k],-v[j,k]))%360
   yield [sid,date,obs,direction,abs((direction-obs+180)%360-180)]
if __name__=='__main__':
 import sys
 for yr in sys.argv[1:]:
  rows=list(test(int(yr)))
  print(yr,len(rows),np.median([r[-1] for r in rows]))
  write('validation'+yr,'id date observed modelled abs_angle_deg',rows)
