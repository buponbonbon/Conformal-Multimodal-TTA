# RUN 442b Recompute transfer and disclosure contrasts by source, package and prevalence.
import pandas as pd, numpy as np,sys
from scipy.stats import binomtest
from pathlib import Path
out=Path('results/E'+sys.argv[1])
m=pd.read_csv('results/E442/manifest.csv').query('status=="ok"').set_index('source')
x=pd.read_csv('results/E442/cells.csv')
assert not m.hash_or_error.duplicated().any()
assert (x.feasible<=x.full).all() and (x.full<=x.individual).all()
x['gain']=x.individual-x.full
x['strict']=x.gain>0
t=x.groupby(['source','arm'])[['gain','strict','full']].mean().unstack()
assert len(t)==len(m) and x.groupby(['source','arm']).size().eq(8).all()
g=t.groupby(t.index.str.split('/').str[0]).mean()
rows=[]
for key,z in [('task',t),('package',g),('rare',t.loc[m.minority<.2]),('other',t.loc[m.minority>=.2])]:
    if not len(z): continue
    diff=(z.strict.selective-z.strict.random).round(10)
    w,l=sum(diff>0),sum(diff<0)
    p=binomtest(w,w+l).pvalue if w+l else 1.
    k=sum(z.strict.random>.1)
    vals=[key,len(z),k,binomtest(k,len(z)).pvalue,*z.strict.mean(),*z.gain.mean(),*z.full.mean(),w,len(z)-w-l,l,p]
    rows.append(vals)
    print(*[round(v,6) if isinstance(v,float) else v for v in vals])
pd.DataFrame(rows,columns='group n pass signP random selective gainR gainS fullR fullS wins ties losses shiftP'.split()).to_csv(out/'stats.csv',index=False)
rates=[]
for pkg in g.index:
    z=t.loc[t.index.str.split('/').str[0]!=pkg]
    rates.append([pkg,(z.strict.random>.1).mean(),(z.strict.selective-z.strict.random).mean()])
pd.DataFrame(rates,columns=['omit','success','change']).to_csv(out/'deletion.csv',index=False)
print('PASS leave-package-out rates',np.min([p[1:] for p in rates],axis=0),np.max([p[1:] for p in rates],axis=0))
