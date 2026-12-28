# Smoke-test analysis with completed years only, discarding provisional output
import analyze as a,numpy as np
from compile_data import read
a.S=np.concatenate([read(y,4)['sums'] for y in range(1960,2008)])
a.years=a.years[:47];a.ix=a.ix[:47];a.folds=[(a.ix[(a.ix<j-1)|(a.ix>j+5)],a.ix[j:j+5]) for j in range(0,47,5)]
a.features=[r[:49] for r in a.features]
a.records=[];a.history=[];a.sensitivity=[]
a.cuts=lambda v:''
for r in a.st:r['annual']=''
a.one('Annual',1,12)
