# RUN 468b Keep r=2 as rejection control and use e=r=1 for supported equality regime.
# RUN 468 Exhaustive compatibility oracle and masked-reply invariance on tied scores.
from tree19 import Tree,covers
import numpy as np,itertools
from scipy.stats import rankdata
from strong18 import Strong
rng=np.random.default_rng(468)
def make(keys):
    return [(dict(zip(keys,b)),int(rng.integers(5)),None) for b in itertools.product([0,1],repeat=len(keys))]
def lookup(t,y):
    v,=[v for a,v,_ in t if all(y[i]==j for i,j in a.items())]
    return v
for i in range(1000):
    a,b=[make(rng.choice(4,rng.integers(1,4),False)) for _ in range(2)]
    assert covers(a,b)==all(lookup(a,y)>=lookup(b,y) for y in itertools.product([0,1],repeat=4))
a=[({0:0},1,None),({0:1},3,None)]
assert covers(a,a) and not covers([({1:0},1,None),({1:1},3,None)],a)
for n in range(192):
    d=np.diff((2*rankdata(rng.integers(4,size=(5,2,10)),axis=2)).astype(int),axis=1)[:,0]
    o=np.r_[np.ones(5,int),np.zeros(5,int)]
    c=rng.integers(1,5,10)
    e,r=[(1,0),(3,1),(1,1)][n%3]
    y=rng.integers(2,size=10)
    b=int(rng.integers(1,15))
    try:Tree(d,o,c,2,2).val(y,o)
    except ValueError:pass
    else:raise AssertionError("unsupported cap accepted")
    a=Tree(d,o,c,e,r)
    s=a.run(y,b,'B')
    z=np.where(s,y,1-y)
    assert np.array_equal(s,a.run(z,b,'B'))
    assert (s-o)@c<=b and a.val(y,s)>=a.val(y,Strong(d,o,c,e,r).run(y,b,'B'))
print('PASS 1000 tree pairs, 2 fixtures, 192 hidden-label flips with ties')
