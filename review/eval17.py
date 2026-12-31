# RUN 444 Test optimized covering prices only on unresolved one-gap full survivor sets.
from joint12 import *
from cover17 import separate
import json,pandas as pd
from pathlib import Path
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E430/comparison.csv')
y0=x.query('hybrid==upper9 and hybrid==lower9+1')
certs=[]
for name,_,y,d,_ in panels(10):
    for seed in [383,384,385]:
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for (e,r),z in y0[(y0.panel==name)&(y0.seed==seed)].groupby(['e','r']):
            M=solve(d,y,o,c,int(e),int(r),z.budget.tolist())[0]
            data=cuts(d,y,o,c,e,r)
            for mask,(i,row) in zip(M,z.iterrows()):
                assert mask.sum()==row.hybrid
                w,lb=separate(data,mask,row.budget)
                if lb>row.budget:
                    certs.append(dict(index=i,weights=w,minimum=lb))
                    assert row.lower9>=0
(out/'proofs.json').write_text(json.dumps(certs))
p=sum(x.loc[c['index'],'lower9']>0 for c in certs)
print('PASS' if p else 'HOLD',len(y0),'eligible',len(certs),'new',p,'positive')
