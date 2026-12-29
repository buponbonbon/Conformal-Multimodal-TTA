import numpy as np
Q=10**9

def score(A,c,B):
    # A is summed integer recovery per hidden item. Costs 1..5 divide 60.
    ids=np.argsort(-A*(60//c),kind='stable')
    spend=np.cumsum(c[ids])
    x=np.zeros(len(c),dtype=np.int64)
    x[ids]=np.minimum(c[ids],np.maximum(0,B-spend+c[ids]))*(60//c[ids])
    return x

def count13(data,M,B,audit=None):
    a,t,c=data
    assert len(M)<=190 and np.all((c>=1)&(c<=5)) and a.min(initial=0)>=0
    j=np.flatnonzero(M&(t>0))
    free=int(M.sum()-len(j))
    if not len(j):return free,free
    t=t[j]
    a=np.minimum(a[j],t[:,None])
    # Round each coefficient upward once, then certify each trial in integer units.
    assert t.max()<10**9 and len(c)<=1024
    R=(a*Q+t[:,None]-1)//t[:,None]
    w=np.full(len(j),10000,dtype=np.int64)
    best=int(M.sum())
    for step in range(16):
        x=score(w@R,c,B)
        coverage=R@x
        # Dot product remains below 190*10000*60*1024*1e9 only
        # if summed as Python ints.
        cost=sum(int(k)*int(v) for k,v in zip(w,coverage))
        if audit is not None:audit(a,t,c,w,B,cost)
        best=min(best,free+((10000*len(j)-int(w.sum()))*60*Q+cost)//(10000*60*Q))
        if step==0:unit=best
        if best==free:break
        w=np.rint(np.clip(w+(1-coverage/(60*Q))*10000/np.sqrt(step+1),0,10000)).astype(np.int64)
    return unit,best
