"""Compare the same prefix and coalition bounds with and without budget reuse."""
import sys
from pathlib import Path
import json
from time import perf_counter
from statistics import median
import numpy as np
from bounds import bracket
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'budgetlab'))
from portfolio import contrasts, verdict


def fixed(d,y,order,b):
    m,n=d.shape
    z=np.full(n,-1)
    z[order[:b]]=y[order[:b]]
    lo=int(np.count_nonzero(verdict(d,z)))
    s=verdict(d,y)
    g=np.maximum(0,d*s[:,None]*(2*y-1))
    h=abs(d).sum(1)//2+np.where(s>0,1,-(n*n//200))
    i,j=np.triu_indices(m,1)
    a=np.vstack((g,g[i]+g[j]))
    demand=np.r_[h,h[i]+h[j]]
    masks=np.r_[1<<np.arange(m),(1<<i)+(1<<j)]
    top=np.partition(a,n-b,axis=1)[:,n-b:].sum(1) if b else 0
    candidates=np.arange(1<<m)
    for mask in masks[top<demand]:
        candidates=candidates[candidates&mask!=mask]
    return lo,max(int(c).bit_count() for c in candidates)


def compare(d,y,order,budgets,reps):
    times=[[],[]]
    outputs=[None,None]
    for r in range(reps):
        for mode in (r%2,1-r%2):
            t=perf_counter()
            if mode:
                cuts,first,curve=bracket(d,y,order)
                out=[curve[b] for b in budgets]
            else:
                out=[fixed(d,y,order,b) for b in budgets]
            times[mode].append(perf_counter()-t)
            outputs[mode]=out
        assert outputs[0]==outputs[1]
    assert all(0<=l<=h<=len(d) for l,h in curve)
    assert all(x<=u and y<=v for (x,y),(u,v) in zip(curve,curve[1:]))
    return times,outputs[0]


if __name__=='__main__':
    k=int(sys.argv[1])
    rng=np.random.default_rng(k)
    if k==253:
        s=Path('budgetlab/audit.html').read_text().split("demo').onclick=()=>show(")[1]
        a=json.JSONDecoder().raw_decode(s)[0]
        panels=[(np.array(a['scores']),np.array(a['y']))]
    else:
        panels=[(rng.integers(0,8 if k==254 else 500,(20,1024)),
                 rng.binomial(1,p,1024)) for p in (.01,.1,.5,.9,.99)]
    totals=np.zeros(2)
    records=[]
    for scores,y in panels:
        d=contrasts(scores,[(i,i+1) for i in range(0,20,2)])
        order=rng.permutation(len(y)).tolist()
        grid=list(range(0,1025,16))
        times,out=compare(d,y,order,grid,4)
        totals+=list(map(median,times))
        records.append(dict(seconds=times,curve=out))
    Path(f'results/E{k}/times.json').write_text(json.dumps(records))
    gain=100*(1-totals[1]/totals[0])
    print(len(records)*65,'matched. seconds independent %.4f shared %.4f reduction %.2f%%'%(*totals,gain),'PASS' if gain>=30 else 'FAIL')
