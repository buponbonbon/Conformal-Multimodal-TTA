# RUN 482 Exact adaptive correction game and pathwise review switch vs index-order purchase-first.
import itertools,sys,functools
import numpy as np,pandas as pd
from pathlib import Path
rng=np.random.default_rng(482)
bits=lambda n:list(itertools.product((0,1),repeat=n))
world=np.array(bits(6))
rows=[]
for trial in range(24):
    scores=rng.integers(4,size=(4,2,6))
    y0=tuple(rng.integers(2,size=3))+(-1,)*3
    c=rng.integers(1,4,size=6)
    verdict=[]
    for w in world:
        d=scores[:,:,w==1][:,:,:,None]-scores[:,:,w==0][:,:,None,:]
        z=(np.sign(d)+1).sum((2,3))
        verdict.append(50*(z[:,0]-z[:,1])>sum(w)*(6-sum(w)))
    verdict=np.array(verdict)
    @functools.cache
    def count(y,m):
        a=np.array(y)
        changes=(world!=a)&(a>=0)
        ok=(changes.sum(1)<=1)&~changes[:,[i for i in m if i<3]].any(1)
        return int(sum(verdict[ok].all(0)==verdict[ok].any(0)))
    def update(y,i,t):
        return y[:i]+(t,)+y[i+1:]
    @functools.cache
    def opt(y,m,b,flip):
        best=count(y,m)
        for i in range(6):
            if i in m or c[i]>b:continue
            replies=(0,1) if i>=3 or not flip else (y[i],)
            best=max(best,min(opt(update(y,i,t),m|{i},b-c[i],flip or (i<3 and t!=y[i])) for t in replies))
        return best
    def outcome(plan):
        return np.array([[count(tuple((y0[i]^int(i==f)) if i in plan else y0[i] for i in range(3))+tuple(h[j] if j+3 in plan else -1 for j in range(3)),plan) for h in bits(3)] for f in [-1,0,1,2]])
    for b in range(1,6):
        cash=b;pf=set()
        for i in [3,4,5,0,1,2]:
            if c[i]<=cash:pf.add(i);cash-=c[i]
        ref=outcome(frozenset(pf))
        best=ref;bad=accepted=naive=0
        for mask in bits(3):
            plan=frozenset(i for i,v in enumerate(mask) if v)
            if sum(c[i] for i in plan)>b:continue
            alt=outcome(plan)
            safe=all(alt[j,0]>=max(ref[j]) for j in range(4))
            assert safe==bool((alt>=ref).all())
            if safe:
                accepted+=1
                if (alt.min(),alt.sum())>(best.min(),best.sum()):best=alt
            else:
                bad+=1
                naive+=int((alt[0]>=ref[0]).all())
        exact=opt(y0,frozenset(),b,False)
        assert (best>=ref).all() and exact>=best.min()
        rows.append([trial,b,ref.min(),best.min(),exact,accepted,bad,naive,int(sum((best>ref).flat))])
x=pd.DataFrame(rows,columns='trial b pf guard optimum accepted unsafe naive wins'.split())
x.to_csv(Path('results/E'+sys.argv[1])/'game.csv',index=False)
print(x.sum().to_dict())
print('PASS' if x.wins.sum() and x.unsafe.sum() else 'HOLD','120 cells. Exact matches',sum(x.guard==x.optimum),'strict minima',sum(x.guard>x.pf),'better paths',x.wins.sum())
