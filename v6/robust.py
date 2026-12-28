"""Exact adverse completion by sorted prefixes for up to e errors among observed rows."""
import numpy as np
def extremes(d,y,S,e):
    n=len(y)
    assert len(S)==n and e>=0
    keep=S&(y==1)
    p=int(keep.sum())
    # Classes of moves: hidden positive, visible 0 to 1, visible 1 to 0.
    H=np.flatnonzero(~S)
    P=np.flatnonzero(S&~keep)
    N=np.flatnonzero(keep)
    q=np.arange(len(H)+1)
    base=d[:,keep].sum(1)
    def bound(sign):
        def prefix(vals):
            return np.c_[np.zeros(len(d),dtype='int64'),np.sort(vals,axis=1).cumsum(1)]
        h=prefix(sign*d[:,H])
        a=prefix(sign*d[:,P])
        c=prefix(-sign*d[:,N])
        opt=np.full(len(d),2**60,dtype='int64')
        for i in range(min(e,len(P))+1):
            for j in range(min(e-i,len(N))+1):
                t=p+i-j+q
                values=50*(h+(sign*base+a[:,i]+c[:,j])[:,None])-sign*t*(n-t)
                opt=np.minimum(opt,values.min(1))
        return sign*opt
    return bound(1),bound(-1)
def certified(d,y,S,e):
    lo,hi=extremes(d,y,S,e)
    return (lo>0)|(hi<=0)
