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
    require(type(p)==dict and set(p)=={'labels','pairs','known','cost','errors','reviewErrors'})
    y=p['labels'];pairs=p['pairs']
    require(type(y)==list and 2<=len(y)<=12 and type(pairs)==list and 1<=len(pairs)<=10)
    n=len(y)
    integers(y,n,0,1);integers(p['known'],n,0,1);integers(p['cost'],n,1,20)
    integers([p['errors']],1,0,n)
    integers([p['reviewErrors']],1,0,min(1,p['errors']))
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
    # Both disagreement caps must hold for a surviving reversal.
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
            ok[live]=((plans[live]@(plans[i]*(1-O))+base[i])>e)|((plans[live]@(plans[i]*O))>p['reviewErrors'])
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
    if len(O)<=8:
        d,y,_,_,_=parse(p)
        k=plans.sum(1)
        flags=50*plans@d.T>(k*(len(O)-k))[:,None]
        bits=1<<np.arange(len(O))
        fixed,adapt,_=minimax(flags,int(O@bits),int((O*y)@bits),c,e,p['reviewErrors'])
        res.update(fixed=fixed.tolist(),adaptive=adapt.tolist())
    return res
def verify(obj):
    require(type(obj)==dict and set(obj)=={'input','frontier'})
    import json
    require(json.dumps(obj['frontier'],sort_keys=True)==json.dumps(solve(obj['input']),sort_keys=True))
    return True

from functools import lru_cache
def minimax(flags,O,visible,c,e,r):
    """flags[z,j] is public predicate table. No hidden archive passed."""
    n=len(c);full=(1<<n)-1
    assert visible&~O==0
    ids=np.arange(1<<n)
    pop=np.array([i.bit_count() for i in ids])
    fees=np.array([sum(t for i,t in enumerate(c) if a>>i&1) for a in ids])
    static=np.full(len(ids),flags.shape[1],int)
    B=sum(c)+1
    @lru_cache(None)
    def visit(a,x):
        diff=ids^x
        feasible=(pop[diff&(O|a)]<=e)&(pop[diff&O&a]<=r)
        value=int((flags[feasible]==flags[x]).all(0).sum())
        static[a]=min(static[a],value)
        best=np.full(B-fees[a],value)
        for i,t in enumerate(c):
            bit=1<<i
            if a&bit:continue
            z=visit(a|bit,x)
            if not bit&O:z=np.minimum(z,visit(a|bit,x|bit))
            best[t:]=np.maximum(best[t:],z)
        return best
    adaptive=visit(0,visible)
    fixed=np.zeros(B,int)
    np.maximum.at(fixed,fees,static)
    return np.maximum.accumulate(fixed),adaptive,fees
