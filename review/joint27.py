# RUN 516 Exact safe feedback with two changes and random bounded service times.
import numpy as np, pandas as pd,sys
from pathlib import Path
from functools import lru_cache
out=Path('results/E'+sys.argv[1])
S=range(64)
W=[w for w in S if w.bit_count()<=2]
bits=np.array([[(w>>i)&1 for i in range(6)] for w in S])
rows=[]
for seed in (516,1516):
    rng=np.random.default_rng(seed)
    for trial in range(40):
        X=rng.integers(4,size=(4,2,6))
        y=int(rng.integers(64))
        diff=X[:,:,:,None]-X[:,:,None,:]
        ranks=np.sign(diff).sum(3)
        d=ranks[:,0]-ranks[:,1]
        p=bits.sum(1)
        v=50*bits@d.T>(p*(6-p))[:,None]
        direct=np.array([50*((np.sign(a[:,:,b==1][:,:,:,None]-a[:,:,b==0][:,:,None,:])+1).sum((2,3))@np.array([1,-1]))>b.sum()*(6-b.sum()) for b in bits for a in [X]])
        assert np.array_equal(direct,v)
        @lru_cache(None)
        def count(m,f):
            z=y^f
            ix=[z]+[z^(1<<i) for i in range(6) if not (m>>i)&1]
            return int((v[ix]==v[z]).all(0).sum())
        for budget in (4,6,8):
            F=max((m for m in S if 2*m.bit_count()<=budget),key=lambda m:sum(count(m,m&w) for w in W))
            ref={w:count(F,w&F) for w in W}
            @lru_cache(None)
            def dp(m,f,b,mode):
                worlds=W if mode=='time' else [w for w in W if w&m==f]
                safe=mode in ('safe','slow')
                stop=sum(count(m,w&m) for w in worlds)
                value=stop*2**(6-m.bit_count())
                if safe and any(count(m,f)<ref[w] for w in worlds):value=-1
                best=value,0
                if b>=2:
                    for i in range(6):
                        h=1<<i
                        if m&h:continue
                        replies=[0] if mode=='time' else sorted({w&h for w in worlds})
                        scores=[dp(m|h,f|r,b-t,mode)[0] for r in replies for t in ((2,2) if mode=='slow' else (1,2))]
                        if min(scores)>=0 and sum(scores)>best[0]:best=sum(scores),h
                return best
            values=[dp(0,0,budget,k)[0] for k in ('safe','slow','time','free')]
            base=64*sum(ref.values())
            assert values[3]>=max(values) and values[0]>=values[1]>=base
            gain=wins=two=0
            for w in W:
                for t in S:
                    m=f=0;b=budget
                    while True:
                        h=dp(m,f,b,'safe')[1]
                        if not h:break
                        assert not m&h and b>=2
                        b-=1+bool(t&h);m|=h;f=w&m
                    z=bits[y^f]
                    flips=bits!=z
                    ok=(flips.sum(1)<=1)&~flips[:,bits[m]==1].any(1)
                    delta=int((direct[ok].all(0)==direct[ok].any(0)).sum())-ref[w]
                    assert delta>=0 and b>=0
                    gain+=delta;wins+=delta>0;two+=delta*(w.bit_count()==2)
            assert gain==values[0]-base
            rows.append([seed,trial,budget,F,base,*values,wins,two])
            dp.cache_clear()
        count.cache_clear()
    print(seed,flush=True)
x=pd.DataFrame(rows,columns='seed trial budget fixedmask base safe slow time free wins two'.split())
x.to_csv(out/'joint.csv',index=False)
for seed,g in x.groupby('seed'):
    print(seed,g[['base','safe','slow','time','free','wins','two']].sum().to_dict(),[sum(g.safe>g[k]) for k in ['base','slow','time']])
print('PASS',len(x)*1408,'histories, safe gains',sum(x.safe-x.base),'wins',sum(x.wins),'two',sum(x.two))
