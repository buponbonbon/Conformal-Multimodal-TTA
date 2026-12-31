# RUN 521 Independent random rankings, terminal gains and paired kernel timing.
from fast28 import *
import sys,time,pandas as pd
rows=[]
for n in (128,512,1024,4096):
    for seed in range(521,531):
        rng=np.random.default_rng(seed)
        d=contrast(rng.random((32,n)))
        y=rng.integers(2,size=n)
        c=rng.integers(1,3,size=n)
        ans=y^(rng.random(n)<.05)
        u=np.zeros(n,bool)
        fast(d,y,u)
        t=time.perf_counter()
        for _ in range(5):a=fast(d,y,u)
        elapsed=(time.perf_counter()-t)/5
        t=time.perf_counter()
        check=slow(d,y,u)
        baseline=time.perf_counter()-t
        assert np.array_equal(check,a[1:3])
        for b in [8,16,32]:
            ref,safe,size,veto=simulate(d,y,ans,c,b,'safe')
            rows.append([n,seed,b,ref,safe,size,veto,elapsed,baseline])
    x=pd.DataFrame(rows,columns='n seed budget ref safe size veto fast slow'.split())
    x.to_csv('results/E'+sys.argv[1]+'/scale.csv',index=False)
    g=x[x.n==n]
    print(n,'ms',1000*g.fast.median(),'speedup',(g.slow/g.fast).median(),'gain',sum(g.safe-g.ref),'wins',sum(g.safe>g.ref),flush=True)
print('PASS oracle and feasibility; gains by size',x.assign(gain=x.safe-x.ref).groupby('n').gain.sum().tolist())
