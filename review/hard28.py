# RUN 522f Check adaptive embedding against direct pairs and full small decision games.
from functools import lru_cache
import itertools, numpy as np
def sets(n,b):
    return (sum(1<<i for i in x) for j in range(b+1) for x in itertools.combinations(range(n),j))
checks=games=0
for v in (1,2,3,4,5,6):
    n=6*v+2;L=5*v
    edges=list(range(1,1<<v))
    X=np.empty((len(edges),2,n),int)
    for i,h in enumerate(edges):
        idx=[j for j in range(v) if h>>j&1]+list(range(v,v+L))
        seq=idx+[j for j in range(n) if j not in idx]
        b=np.argsort(seq);a=b.copy()
        a[idx]=np.roll(b[idx],-L)
        X[i]=[a,b]
    truth={}
    for w in sets(n,3):
        y=np.array([bool((w>>i&1)^(i>=n-2)) for i in range(n)])
        z=np.sign(X[:,:,y][:,:,:,None]-X[:,:,~y][:,:,None,:]).sum((2,3))
        verdict=50*(z[:,0]-z[:,1])>y.sum()*(n-y.sum())
        assert np.array_equal(verdict,[bool(h&w) for h in edges])
        truth[w]=sum(1<<j for j,flag in enumerate(verdict) if flag)
        checks+=len(edges)
    if v!=3:continue
    bits=(1<<len(edges))-1
    @lru_cache(None)
    def stable(m,f):
        mask=bits
        for i in range(n):
            if not m>>i&1:mask&=bits^(truth[f] ^ truth[f|(1<<i)])
        return np.array([(mask&g).bit_count() for g in range(bits+1)])
    @lru_cache(None)
    def opt(m,f,left):
        best=stable(m,f)
        if left:
            for i in range(n):
                b=1<<i
                if m&b:continue
                z=opt(m|b,f,left-1)
                if f.bit_count()<2:z=np.minimum(z,opt(m|b,f|b,left-1))
                best=np.maximum(best,z)
        return best
    for q in range(4):
        vals=opt(0,0,q)
        for g,x in enumerate(vals):
            target=max(sum(1 for j,h in enumerate(edges) if g>>j&1 and h&m==h) for m in sets(v,q))
            assert x==target
            games+=1
    stable.cache_clear();opt.cache_clear()
print('PASS',checks,'direct pair predicates;',games,'adaptive games')
