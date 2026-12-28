# RUN 328 Strict inclusion on realizable tied ranks. Exhibit old feasible rational x, new exclusion and exhaustive completion check.
from common import *
from fractions import Fraction
from math import lcm
from itertools import combinations
def run():
    rng=np.random.default_rng(328)
    for trial in range(3000):
        n=10
        y=rng.integers(2,size=n)
        s=rng.integers(3,size=(4,n))
        d=contrasts(s,[(0,1),(2,3)])
        if max(verdict(d,y))<1:continue
        for b in range(n-1,0,-1):
            A,h,_=sandwich(d,y,b)
            lp=linprog(-np.ones(n),A_ub=A,b_ub=h,bounds=(0,1))
            if not lp.success or -lp.fun<n-b-1e-9:break
            if -lp.fun>n-b+0.5:continue
            proof=prove(d,y,b,2)
            if not proof or not proof[0]:continue
            x=[Fraction(float(t)).limit_denominator(100000) for t in lp.x]
            if sum(x)<n-b:continue
            x=[v*(n-b)/sum(x) for v in x]
            if not all(0<=v<=1 for v in x) or not all(sum(int(c)*v for c,v in zip(row,x))<=int(rhs) for row,rhs in zip(A,h)):continue
            replay(d,y,b,proof)
            z=(np.arange(1<<n)[:,None]>>np.arange(n))&1
            wins=lambda a:(a[:,None]>a)+(a[:,None]>=a).astype(int)
            def scores(a):return (z@wins(a)*(1-z)).sum(1)
            flags=np.array([50*(scores(a)-scores(c))>z.sum(1)*(n-z.sum(1)) for a,c in s.reshape(2,2,n)]).T
            for J in combinations(range(n),b):
                assert len(np.unique(flags[(z[:,J]==y[list(J)]).all(1)],axis=0))>1
            obj=dict(labels=y.tolist(),pairs=s.reshape(2,2,n).tolist(),budget=b,proof=proof)
            Path('results/E'+sys.argv[1]+'/strict.json').write_text(json.dumps(dict(packet=obj,x=list(map(str,x)))))
            print('PASS strict inclusion trial',trial,'budget',b,'all 1024 completions')
            return
    print('HOLD no example')
run()
