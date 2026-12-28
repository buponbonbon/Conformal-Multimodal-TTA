"""Exact one-round audit on small archives via a finite multicover."""
import numpy as np
from scipy.stats import rankdata

def require(ok):
    if not ok:raise ValueError('invalid audit')
def array(a,n):
    require(type(a)==list and len(a)==n)
def integers(a,n,lo,hi):
    array(a,n)
    require(all(type(v)==int and lo<=v<=hi for v in a))
def parse(p):
    require(type(p)==dict and set(p)=={'labels','pairs','known','cost','errors'})
    y=p['labels'];pairs=p['pairs']
    require(type(y)==list and 2<=len(y)<=12 and type(pairs)==list and 1<=len(pairs)<=10)
    n=len(y)
    integers(y,n,0,1);integers(p['known'],n,0,1);integers(p['cost'],n,1,20)
    integers([p['errors']],1,0,n)
    for pair in pairs:
        array(pair,2)
        for a in pair:integers(a,n,-1000000,1000000)
    R=(2*rankdata(pairs,axis=2)).astype('int64')
    return R[:,0]-R[:,1],np.array(y),np.array(p['known']),np.array(p['cost']),p['errors']
def options(p):
    d,y,O,c,e=parse(p)
    n=len(y)
    plans=np.arange(1<<n)[:,None]>>np.arange(n)&1
    z=plans^y
    k=z.sum(1)
    flags=50*z@d.T>(k*(n-k))[:,None]
    # A completion differs on D. In units of disagreement a review
    # adds e to a known row, a purchase adds one to a hidden row.
    # Only inclusion-minimal bad difference sets need testing.
    accepted=[]
    base=plans@O
    for bad in (flags!=flags[0]).T:
        minimal=bad.copy()
        closure=bad.copy()
        for j in range(n):
            a=closure.reshape(-1,2,1<<j)
            minimal.reshape(-1,2,1<<j)[:,1]&=~a[:,0]
            a[:,1]|=a[:,0]
        ids=np.flatnonzero(minimal)
        ok=np.ones(len(plans),bool)
        for i in ids:
            if base[i]>e:continue
            live=np.flatnonzero(ok)
            if not len(live):break
            weight=plans[i]*np.where(O,e,1)
            ok[live]=(plans[live]@weight+base[i])>e
        accepted.append(ok)
    return plans,plans@c,np.array(accepted).T
def solve(p):
    plans,fees,good=options(p)
    _,_,O,c,e=parse(p)
    reviews=plans@O
    buys=plans@(1-O)
    res={}
    for name,allowed in [('buy',reviews==0),('review',buys==0),('joint',fees>=0)]:
        # Max certified count, then min fee, then smallest mask.
        best=0;path=[]
        values=good.sum(1)
        for b in range(int(c.sum())+1):
            for i in np.flatnonzero(allowed&(fees==b)):
                if values[i]>values[best]:best=int(i)
            path.append([int(values[best]),int(fees[best]),best])
        res[name]=path
    return res
def verify(obj):
    require(type(obj)==dict and set(obj)=={'input','frontier'})
    import json
    require(json.dumps(obj['frontier'],sort_keys=True)==json.dumps(solve(obj['input']),sort_keys=True))
    return True
