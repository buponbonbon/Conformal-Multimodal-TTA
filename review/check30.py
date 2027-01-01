# RUN 544 Verify fractional rejections by a separate dual calculation and check all small plans.
from pathlib import Path
import sys,itertools,numpy as np,pandas as pd
from scipy.stats import rankdata
sys.path[:0]=['v10','v8']
from improve9lib import solve
rng=np.random.default_rng(544)
checks=0
for n in range(4,10):
 for rep in range(12):
    y=rng.integers(2,size=n);o=rng.integers(2,size=n);o[:2]=[0,1]
    c=rng.integers(1,6,size=n)
    e=int(rng.integers(1,4));r=rep%2
    scores=rng.integers(5,size=(8,n))
    d=np.diff((2*rankdata(scores,axis=1)).astype(int).reshape(4,2,n),axis=1)[:,0]
    H=np.flatnonzero(o==0)
    p=y.sum();F=50*(d@y)-p*(n-p);s=np.where(F>0,1,-1)
    a=np.maximum(0,s[:,None]*(50*d[:,H]+2*p-n)*(2*y[H]-1)-(F>0)[:,None]*(max(np.bincount(y[H]))+e))
    t=a.sum(1)-abs(F)+(F>0)
    np.put_along_axis(a,np.argsort(-a)[:,:e],0,axis=1)
    a=np.minimum(a,np.maximum(t[:,None],0))
    bits=np.array(list(itertools.product((0,1),repeat=n)))
    z=y^bits;P=z.sum(1)
    bad=(50*(z@d.T)>P[:,None]*(n-P[:,None]))!=(F>0)
    for plan in bits:
        valid=(bits@((o+plan)>0)<=e)&(bits@((o+plan)==2)<=r)
        assert ((a@plan[H]>=t)|bad[valid].any(0)).all()
        checks+=1
print('exhaustive plans',checks)
count=0
def dual(W,a,t,c,B,first,keep,sel):
 global count
 assert (W>=0).all() and np.all(W*(1-sel)==0)
 vals=W@a
 # upper bound for any purchases, denominator 60
 price=vals[np.arange(len(W)),first]*(60//c[first])
 cap=price*B+np.maximum(0,60*vals-price[:,None]*c).sum(1)
 assert (cap[~keep]<60*(W[~keep]@t)).all()
 count+=int((~keep).sum())
src=Path('review/search30.py').read_text()
src=src.replace('            if not ok.any():break','            dual(W,a,t,cost,B,nextrow,ok,sel)\n            if not ok.any():break')
src=src.replace("x.to_csv(out/'paired.csv',index=False)","pd.testing.assert_frame_equal(x,pd.read_csv('results/E541/paired.csv'))")
exec(compile(src,'search30.py','exec'))
assert (x.groupby(['panel','seed','e','r'])[['lo','hi']].diff().fillna(0)>=0).all().all()
assert sum(x.hybrid-x.lower9)==3733
print('PASS exact replay, dual rejections',count,'closed',sum(x.lo==x.hi),'gap',sum(x.hi-x.lo))
