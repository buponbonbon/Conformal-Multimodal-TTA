# RUN 431b Import project paths before portfolio and replay the same capacity checks.
# RUN 431 Recompute all scaling bounds with independent capacity checks.
import pandas as pd
from pathlib import Path
from joint12 import *
from portfolio import contrasts
from count13 import count13
checks=0
def verify(a,t,c,w,B,cost):
    global checks
    q=10**9
    # Independent upward rounding and integer dual price via expanded unit prices
    v=np.zeros(len(c),dtype=np.int64)
    for row,need,k in zip(a,t,w):
        v+=k*(-((-q*row)//need))
    density=[60*int(z)//int(p) for z,p in zip(v,c)]
    units=sorted((z for z,p in zip(density,c) for _ in range(int(p))),reverse=True)
    price=units[B] if B<len(units) else 0
    dual=B*price+sum(max(0,60*int(z)-price*int(p)) for z,p in zip(v,c))
    assert dual==cost
    checks+=1

import time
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
                unit,best=count13(data,mask,b,verify)
                ms=1000*(time.perf_counter()-t1+prep/len(bs))
                s=o.copy();s[order[c[order].cumsum()<=b]]+=1
                l,h=np.hstack([scan(p,y,s,e,r) for p in parts])
                lo=int(((l>0)|(h<=0)).sum())
                assert lo<=best<=unit<=mask.sum()
                rows.append([name,m,e,r,b,lo,mask.sum(),unit,best,ms,1000*(t0-start)/4])
    print(name)
x=pd.DataFrame(rows,columns='panel pairs e r budget feasible individual unit count13 ms mask_ms'.split())
ref=pd.read_csv('results/E429/scale.csv')
assert x.iloc[:,:9].equals(ref.iloc[:,:9])
print('PASS',checks,'capacity checks, matched 432 grid cells')
