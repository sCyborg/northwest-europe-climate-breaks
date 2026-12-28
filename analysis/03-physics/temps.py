import csv,numpy as np
from collections import defaultdict
groups=defaultdict(dict)
with open('../eurobreaks/monthly.csv') as f:
 for r in csv.DictReader(f):
  if r['source']=='KNMI' or (r['source']=='qcf' and r['country']!='NL' and not r['name'].startswith('CET_')):
   groups[r['id']][int(r['year'])*12+int(r['month'])-1]=float(r['C'])
with open('temperatures.csv','w',newline='') as f:
 w=csv.writer(f)
 for sid,a in groups.items():
  if all(i in a for i in range(1960*12+11,2026*12)):w.writerow([sid,*[a[i] for i in range(1960*12+11,2026*12)]])
