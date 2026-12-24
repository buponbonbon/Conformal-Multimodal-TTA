"""Exact integer lower bounds, per panel, without LP or MILP."""
from replay import load
from pathlib import Path
import sys,json
import numpy as np

def twice_rank(x):
    return np.array([2*(x<v).sum()+(x==v).sum()+1 for v in x],dtype=np.int64)

def lower(d,z):
    n=len(z)
    p=np.arange(n+1,dtype=np.int64)
    knots=set(10*(n-2*p[:-1]-1))|set(d[abs(d)<=10*n])|{-10*n,10*n}
    best=n+1
    for t in knots:
        h=(t*p-10*p*(n-p)).min()
        base=np.minimum(0,d-t)
        gain=(d-t)*z-base
        values=h+base.sum()+np.r_[0,np.cumsum(np.sort(gain)[::-1])]
        best=min(best,int(np.searchsorted(values,0,side='right')))
    return best

_,z,a,b,_=load(Path(sys.argv[1]))
r=np.array([twice_rank(v)-twice_rank(u) for u,v in zip(a,b)])
costs=[lower(500*r[np.arange(5)!=j].sum(0)//(5-int(j>=0)),z) for j in range(-1,5)]
print(costs)
assert max(costs)<=550
out=Path('results/E031')
out.mkdir()
(out/'lower.json').write_text(json.dumps(dict(per_panel=costs,lower=max(costs)))+'\n')
