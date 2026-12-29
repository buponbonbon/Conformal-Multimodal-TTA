# RUN 430 Compare count bound, enumeration and combined certificates on complete frozen grid.
from joint12 import *
from count13 import count13
from pathlib import Path
import pandas as pd
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E420/joint.csv')
x['count13']=-1
for name,_,y,d,_ in panels(10):
    for seed in [383,384,385]:
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for (e,r),z in x[(x.panel==name)&(x.seed==seed)].groupby(['e','r']):
            M=solve(d,y,o,c,int(e),int(r),z.budget.tolist())[0]
            assert np.array_equal(z.upper9,M.sum(1))
            data=cuts(d,y,o,c,e,r)
            vals=[count13(data,m,b)[1] for m,b in zip(M,z.budget)]
            x.loc[z.index,'count13']=np.minimum.accumulate(vals[::-1])[::-1]
    print(name)
x['hybrid']=x[['joint','count13']].min(axis=1)
assert len(x)==3888 and x.eval('lower9<=hybrid<=count13<=upper9').all()
x.to_csv(out/'comparison.csv',index=False)
for col in ['joint','count13','hybrid']:
    print(col,'exact',sum(x[col]==x.lower9),'gap',sum(x[col]-x.lower9))
print('tighter',sum(x.count13<x.joint),'weaker',sum(x.count13>x.joint))
gain=(x.joint>x.hybrid)&(x.hybrid==x.lower9)
p=sum(gain&(x.lower9>0))
print('PASS' if p else 'HOLD','hybrid new',sum(gain),'positive',p)
