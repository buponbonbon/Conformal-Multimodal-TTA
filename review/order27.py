# RUN 517b Exact order oracle with adaptive stopping, independent feasibility threshold.
import sys,itertools,math
from functools import cache
import pandas as pd,numpy as np
data=pd.read_csv('results/E516/joint.csv')
rows=[]
for seed in (516,1516):
    rng=np.random.default_rng(seed)
    for j in range(40):
        scores=rng.integers(4,size=(4,2,6))
        y=int(rng.integers(64))
        def positions(x):return tuple(i for i in range(6) if x&(1<<i))
        def value(x):
            a=positions(x);b=positions(63-x)
            q=np.sign(scores[:,:,a][:,:,:,None]-scores[:,:,b][:,:,None,:]).sum((2,3))
            return (q[:,0]-q[:,1])*50>len(a)*len(b)
        table=np.array([value(x) for x in range(64)])
        @cache
        def count(m,f):
            z=y^f
            return int(np.all(table[[z]+[z^(1<<i) for i in positions(63-m)]]==table[z],axis=0).sum())
        W=tuple(x for x in range(64) if len(positions(x))<=2)
        for row in data[(data.seed==seed)&(data.trial==j)].itertuples():
            F=row.fixedmask
            ref=[count(F,w&F) for w in W]
            @cache
            def node(m,f):
                ix=[i for i,w in enumerate(W) if w&m==f]
                ok=count(m,f)>=max(ref[i] for i in ix)
                groups=[]
                for h in positions(63-m):
                    g=m|(1<<h)
                    groups.append(tuple((g,r) for r in sorted({W[i]&g for i in ix})))
                return len(ix),ok,groups
            @cache
            def need(m,f):
                _,ok,G=node(m,f)
                return 0 if ok else 2+min((max(need(*u) for u in group) for group in G),default=100)
            @cache
            def solve(m,f,t):
                n,ok,G=node(m,f)
                size=6-len(positions(m))
                stop=n*count(m,f)*2**size if ok else -10**9
                best=stop
                if t<2 or not G:vec=np.full(math.factorial(size),stop)
                else:
                    parts=[]
                    for group in G:
                        kids=[solve(*u,t-d) for u in group for d in [1,2]]
                        best=max(best,sum(k[0] for k in kids))
                        parts.append(np.maximum(stop,np.maximum(-10**9,sum(k[1] for k in kids))))
                    vec=np.concatenate(parts)
                assert (best>=0)==(need(m,f)<=t)
                return best,vec
            best,orders=solve(0,0,row.budget)
            assert len(orders)==720 and best==row.safe and best>=max(orders)>=row.base
            rows.append([seed,j,row.budget,row.base,max(orders),best,need(0,0)])
            solve.cache_clear();need.cache_clear();node.cache_clear()
        count.cache_clear()
x=pd.DataFrame(rows,columns='seed trial budget base priority safe need'.split())
x.to_csv('results/E'+sys.argv[1]+'/order.csv',index=False)
for seed,g in x.groupby('seed'):print(seed,sum(g.safe>g.priority),sum(g.priority-g.base),sum(g.safe-g.priority))
print('PASS cells',len(x),'strict',sum(x.safe>x.priority),'gain',sum(x.safe-x.priority))
