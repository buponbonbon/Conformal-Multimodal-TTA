# RUN 522d General exclusion profiles versus all feasible subsets.
from general28 import *
import itertools,time
rng=np.random.default_rng(5224)
tests=0
for trial in range(100):
    n=int(rng.integers(3,11));X=rng.integers(4,size=(10,n))
    d=contrast(X);y=rng.integers(2,size=n);u=rng.random(n)<.3
    bits=np.array(list(itertools.product([0,1],repeat=n)))
    p=bits.sum(1);den=2*p*(n-p)
    scores=np.where(den==0,0,-((-K*d@bits.T)//np.maximum(den,1)))
    for e in (1,3,5):
        v,a,b=multi(d,y,u,e)
        for i in [-1,*np.flatnonzero(~u)]:
            for t in range(1+(i!=-1)):
                z=y.copy();r=u.copy()
                if i!=-1:z[i]^=t;r[i]=True
                diff=bits!=z
                z=scores[:,(diff.sum(1)<=e)&~diff[:,r].any(1)]
                l=z.min(1);h=z.max(1)
                assert np.array_equal([10*K-sum(h-l),sum((l>1000)|(h<=1000))],v if i==-1 else [a,b][t][:,i])
                tests+=1
for n in (1024,4096):
    d=contrast(rng.random((32,n)));y=rng.integers(2,size=n);u=np.zeros(n,bool)
    for e in (0,1,3,5):
        ts=[]
        for _ in range(5):
            t=time.perf_counter()
            z=multi(d,y,u,e) if e else grid(d,y,u)
            ts.append(time.perf_counter()-t)
        if not e:ref=z
        if e==1:assert all(np.array_equal(i,j) for i,j in zip(z,ref))
        print(n,e,round(np.median(ts)*1000,3))
print('PASS',tests,'subset endpoint checks')
