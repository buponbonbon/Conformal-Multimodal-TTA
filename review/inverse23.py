# RUN 497 Independent rank-sum budget feasibility with interleaved reviews and purchases.
# RUN 498b Repeat independent verifier on fresh batch.
import sys,numpy as np,pandas as pd,itertools
from scipy.stats import rankdata
from pathlib import Path
seed=498 if sys.argv[1].startswith('498') else 496
rng=np.random.default_rng(seed)
x=pd.read_csv(f'results/E{seed}/price.csv')
world=np.array(list(itertools.product((0,1),repeat=7)))
replies=world[:16,3:]
states=sorted(itertools.product(*([[0,1]]*3+[[0,1,2]]*4)),key=lambda s:s.count(0))
for trial in range(48):
    d=2*rankdata(rng.integers(4,size=(4,2,7)),axis=2)
    obs=rng.integers(2,size=3);c=rng.integers(1,4,size=7)
    p=world.sum(1)
    truth=(50*world@(d[:,0]-d[:,1]).T>(p*(7-p))[:,None])
    for e,r in [(1,0),(2,1)]:
        data={};archive=np.zeros((16,8),int)
        for s in states:
            a=np.array(s);val=a[3:]-1
            agree=np.all((replies==val)|(val<0),axis=1)
            flips=(world[:,:3]!=obs)
            ok=(flips@a[:3]<=r)&(flips.sum(1)+((world[:,3:]!=val)&(val>=0)).sum(1)<=e)
            v=(truth[ok].max(0)==truth[ok].min(0)).sum()
            price=int(c@(a>0))
            data[s]=(agree,v,price)
            if price<=8:archive[agree,max(0,price-1):]=np.maximum(archive[agree,max(0,price-1):],v)
        old=x[(x.trial==trial)&(x.e==e)]
        assert np.array_equal(archive.max(0),old.peak) and np.array_equal(archive.min(0),old.floor)
        # For each action mask group all observed replies. Test all static plans.
        stop={};fixed={}
        for s,(agree,v,price) in data.items():
            k=tuple(t>0 for t in s)
            req=archive[agree].max(0)
            stop[s]=np.r_[v>=req,v+1>=req]
            fixed[k]=fixed.get(k,True)&stop[s]
        stat=np.min([np.where(g,np.dot(k,c),999) for k,g in fixed.items()],axis=0)
        assert np.array_equal(stat,np.r_[old.static,old.static_relaxed])
        # Boolean feasibility by budget. All actions, including early reviews.
        budgets=np.arange(c.sum()+1)[:,None]
        dp={}
        for s in states:
            good=(budgets>=data[s][2])&stop[s]
            for j,t in enumerate(s):
                if t:continue
                branch=dp[s[:j]+(1,)+s[j+1:]]
                if j>=3:branch=branch&dp[s[:j]+(2,)+s[j+1:]]
                good|=branch
            dp[s]=good
        root=dp[(0,)*7]
        assert root[-1].all() and np.array_equal(root.argmax(0),np.r_[old.adaptive,old.relaxed])
print('PASS seed',seed,'768 budgets, all four costs and both archive extrema')
