# RUN 520 Graph embedding and independent exhaustive AUROC checks.
from fast28 import *
import itertools
rng=np.random.default_rng(520)
tests=0
for j in range(200):
    n=int(rng.integers(3,12))
    X=rng.integers(5,size=(10,n))
    y=rng.integers(2,size=n)
    used=rng.random(n)<.4
    v,a,b,h=fast(contrast(X),y,used)
    def raw(z):
        g=np.sign(X[:,z==1][:,:,None]-X[:,z==0][:,None,:]).sum((1,2))
        return 50*(g[::2]-g[1::2])>z.sum()*(n-z.sum())
    for i in np.flatnonzero(~used):
        for t in [0,1]:
            z=y.copy();z[i]^=t
            mask=np.ones(5,bool)
            for k in np.flatnonzero(~used):
                if k!=i:
                    u=z.copy();u[k]^=1
                    mask&=raw(u)==raw(z)
            assert mask.sum()==[a,b][t][i]
            tests+=1
edges=list(itertools.combinations(range(5),2))
x=[]
for edge in edges:
    r=np.arange(12);s=r.copy()
    for i in edge:s[i],s[i+5]=s[i+5],s[i]
    x.extend([s,r])
y=np.array([0]*10+[1,1])
d=contrast(np.array(x))
for m in range(32):
    u=np.array([bool(m>>i&1) for i in range(12)])
    for g in range(1024):
        idx=[i for i in range(10) if g>>i&1]
        assert fast(d[idx],y,u)[0]==sum(all(u[list(edges[i])]) for i in idx)
print('PASS',tests,'direct reply checks and 32768 graph/subset checks')
