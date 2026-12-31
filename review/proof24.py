# RUN 506 Independent exhaustive tree enumeration at k=2,3,4 and paired budget audit.
from itertools import product
import pandas as pd,numpy as np
from functools import lru_cache
for k in range(2,5):
    A=list(range(2*k+1))
    B=list(range(k,2*k))+list(range(k))+[2*k]
    def signed(y):
        return 100*sum((int(A[i]>A[j])-int(B[i]>B[j])) for i,t in enumerate(y) if t for j,u in enumerate(y) if not u)>sum(y)*(len(y)-sum(y))
    w=list(product([0,1],repeat=k))
    # At a stop, independently enumerate completions and each permissible error.
    @lru_cache(None)
    def cert(state):
        outcomes=set()
        for h in w:
            if any(t!=-1 and h[i]!=t for i,t in enumerate(state)):continue
            y=[0]*k+list(h)+[1]
            outcomes.add(signed(y))
            for i in range(2*k+1):
                if k<=i<2*k and state[i-k]<0:continue
                z=y.copy();z[i]^=1
                outcomes.add(signed(z))
        return int(len(outcomes)==1)
    @lru_cache(None)
    def trees(state):
        paths=[(0,tuple([cert(state)]*len(w)))]
        for i,t in enumerate(state):
            if t!=-1:continue
            branches=[trees(state[:i]+(a,)+state[i+1:]) for a in (0,1)]
            for l,r in product(*branches):
                paths.append((1+max(l[0],r[0]),tuple((l,r)[h[i]][1][j] for j,h in enumerate(w))))
        return paths
    alltrees=trees((-1,)*k)
    goal=[max(v[j] for cost,v in alltrees if cost<=2) for j in range(len(w))]
    assert goal==[int(sum(h)>=2) for h in w]
    assert min(c for c,v in alltrees if all(a>=b for a,b in zip(v,goal)))==k
    print('k',k,'trees',len(alltrees))
a=pd.concat([pd.read_csv(f'results/E{i}/price.csv') for i in (496,498)])
assert (len(a),sum(a.peak==0),sum(a.adaptive>a.B),sum(a.relaxed>a.B),sum(a.static>a.adaptive))==(1536,929,254,8,211)
print('targets above one',sum(a.peak>1),'extra',sum((a.peak>1)&(a.adaptive>a.B)),'after',sum((a.peak>1)&(a.relaxed>a.B)))
assert ((a.adaptive<=a.static)&(a.static<=a.full)&(a.relaxed<=a.adaptive)).all()
x=pd.read_csv('results/E460/cells.csv')
assert (x.source.nunique(),len(x),sum(x.test>x.ref),sum(x.test==x.ref),sum(x.test-x.ref))==(39,468,31,437,32)
print('PASS independent tree enumeration, key RQ6 totals and B+ counts')
