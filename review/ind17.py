# RUN 447 Audit locked contrasts, matched design and descriptive package uncertainty.
import pandas as pd,numpy as np,math,sys
from pathlib import Path
out=Path('results/E'+sys.argv[1])
a=pd.read_csv('results/E440/cells.csv')
stats=pd.read_csv('results/E440/stats.csv')
for row in stats.itertuples():
    z=a[(a.e==row.e)&(a.r==row.r)].groupby(['source','arm']).value.sum().unstack()
    d=z.adaptive-z[row.arm]
    n=sum(d!=0)
    p=min(1,2*sum(math.comb(n,k) for k in range(min(sum(d>0),sum(d<0))+1))/2**n)
    assert np.isclose(row.p,p) and np.isclose(d.mean()/2,row.mean)
x=pd.read_csv('results/E442/cells.csv')
ids=['source','seed','e','r','budget'] if 'seed' in x else ['source','e','r','budget']
v=x.pivot(index=ids,columns='arm',values='full')
assert len(v)==800 and not v.isna().any().any()
x['gain']=x.individual-x.full
x['strict']=x.gain>0
t=x.groupby(['source','arm'])[['strict','gain','full']].mean().unstack()
p=t.groupby(t.index.str.split('/').str[0]).mean()
rng=np.random.default_rng(447)
draws=rng.integers(len(p),size=(20000,len(p)))
rows=[]
for key in ['strict','gain','full']:
    a=p[key].selective-p[key].random
    lo,hi=np.quantile(a.values[draws].mean(1),[.025,.975])
    rows.append([key,a.mean(),lo,hi])
    print(key,a.mean(),lo,hi)
pd.DataFrame(rows,columns='metric mean lo hi'.split()).to_csv(out/'summary.csv',index=False)
print('PASS 12 policy contrasts and 800 matched pairs in',len(p),'packages')
