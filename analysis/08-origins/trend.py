from analyze import *
def compare(v):
 x=ix-32
 def bic(e,k):return 65*np.log(np.mean(e**2))+k*np.log(65)
 def fit(y):return y-y.mean()-x*(x@y)/(x@x)
 b=steps(v)[0]
 base=fit(v)
 q=[(bic(base,2),0)]
 for i in range(10,56):
  z=fit((ix>=i).astype(float))
  q.append((bic(base-z*(base@z)/(z@z),4),1961+i))
 t,yr=min(q)
 return [' '.join(str(1961+i) for i in b[1]),(x@v)/(x@x)*10,b[0]-q[0][0],yr or '',t-q[0][0]]
rows=[]
hist=load('regional_history')
for g in ['NL','Europe']:
 for s in periods:
  for h in horizons:
   for l in [925,850]:
    data=[r for r in hist if r['group']==g and r['season']==s and int(r['days'])==h and int(r['level'])==l]
    for m in ['observed','arrival_C','source_C','source_anomaly_C','change_C','dry_C','remainder_C','source_theta','theta_change']:
     rows.append([g,s,h,l,m,*compare(np.array([float(r[m]) for r in data]))])
write('trend_check','group season days level metric level_breaks linear_per_decade levels_minus_linear_BIC step_added_to_trend change_in_BIC',rows)
