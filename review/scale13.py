# RUN 429 Fixed scalability matrix 18 sources, three widths, two error regimes and four budgets.
from joint12 import *
from count13 import count13
from portfolio import contrasts
import time,pandas as pd
from pathlib import Path
out=Path('results/E'+sys.argv[1])
bs=[128,256,512,768]
rows=[]
for name,S,y,_,_ in panels(10):
    if not name.endswith('_0_10'):continue
    rng=np.random.default_rng(383)
    o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
    c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
    pairs=[(j,j+1) for j in range(0,20,2)]
    pairs+=sorted(set(itertools.combinations(range(20),2))-set(pairs))
    for m in [10,45,190]:
        d=contrasts(S,pairs[:m])
        parts=np.array_split(d,(m+19)//20)
        for e,r in [(1,0),(10,1)]:
            start=time.perf_counter()
            masks=np.hstack([solve(p,y,o,c,e,r,bs)[0] for p in parts])
            t0=time.perf_counter()
            data=cuts(d,y,o,c,e,r)
            prep=time.perf_counter()-t0
            order=np.argsort(-abs(d).sum(0)/c,kind='stable')
            for b,mask in zip(bs,masks):
                t1=time.perf_counter()
                unit,best=count13(data,mask,b)
                ms=1000*(time.perf_counter()-t1+prep/len(bs))
                s=o.copy();s[order[c[order].cumsum()<=b]]+=1
                l,h=np.hstack([scan(p,y,s,e,r) for p in parts])
                lo=int(((l>0)|(h<=0)).sum())
                assert lo<=best<=unit<=mask.sum()
                rows.append([name,m,e,r,b,lo,mask.sum(),unit,best,ms,1000*(t0-start)/4])
    print(name)
x=pd.DataFrame(rows,columns='panel pairs e r budget feasible individual unit count13 ms mask_ms'.split())
x.to_csv(out/'scale.csv',index=False)
assert len(x)==432
for m,g in x.groupby('pairs'):
    gain=g.individual-g.count13
    print(m,'tightened',sum(gain>0),'unit',sum(g.unit<g.individual),'gain',gain.sum(),'median,p95',g.ms.quantile([.5,.95]).round(3).tolist(),'mask median',round(g.mask_ms.median(),3))
print('PASS' if (gain>0).mean()>=.1 and g.ms.median()<1000 else 'HOLD','190 pairs',sum(gain>0),'of 144 median',round(g.ms.median(),3),'ms')
