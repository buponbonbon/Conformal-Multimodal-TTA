# RUN 486 Independent inverse-cost recursion over complete scenario partitions, integer rank check.
import numpy as np,pandas as pd,itertools,functools
from scipy.stats import rankdata
rng=np.random.default_rng(482)
game=pd.read_csv('results/E482/game.csv')
world=np.array(list(itertools.product((0,1),repeat=6)))
for trial in range(24):
    S=rng.integers(4,size=(4,2,6))
    r=2*rankdata(S,axis=2)
    y=rng.integers(2,size=3)
    c=rng.integers(1,4,size=6)
    scenarios=np.array([list(y^(np.arange(3)==i))+list(h) for i in range(-1,3) for h in itertools.product((0,1),repeat=3)])
    p=world.sum(1)
    pred=50*(world@(r[:,0]-r[:,1]).T)> (p*(6-p))[:,None]
    @functools.cache
    def cost(obs):
        known={i:t for i,t in enumerate(obs) if t!=-1}
        group=scenarios
        ok=np.ones(64,bool)
        for i,t in known.items():
            group=group[group[:,i]==t]
            if i<3:ok&=world[:,i]==t
        unstable=[i for i in range(3) if i not in known]+[i for i in known if i>=3]
        expected=np.r_[y,[-1]*3]
        expected[list(known)]=list(known.values())
        ok&=((world[:,unstable]!=expected[unstable]).sum(1)<=1)
        v=sum(pred[ok].max(0)==pred[ok].min(0))
        res=np.where(np.arange(5)<=v,0,999)
        for i,t in enumerate(obs):
            if t!=-1:continue
            sub=[cost(obs[:i]+(u,)+obs[i+1:]) for u in np.unique(group[:,i])]
            res=np.minimum(res,c[i]+np.max(sub,0))
        return res
    a=cost((-1,)*6)
    assert [sum(a<=b)-1 for b in range(1,6)]==game.query('trial==@trial').optimum.tolist()
x=pd.read_csv('results/E481b/cells.csv')
assert (x.groupby('source').size()==12).all()
assert [(sum(x[k]>x.pf),sum(x[k]-x.pf)) for k in ['bp','identity','anytime']]==[(25,26),(24,25),(0,-8)]
a=pd.read_csv('results/E484/targets.csv')
for (n,e),z in x.groupby(['source','e']):
    q=a[(a.task==n)&(a.e==e)]
    for k in ('pf','bp'):
        assert all(q[k].fillna(999)==[min(z.loc[z[k]>=t,'budget'],default=999) for t in q.target])
print('PASS 120 game values via inverse costs, 444 cells and 1110 target queries')
