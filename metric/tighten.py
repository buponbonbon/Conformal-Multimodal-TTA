"""Use the single AUROC necessary bound to certify joint plans."""
from interval import groups,fb,auc
import numpy as np

def tighten(B,A,y,r,original):
    d,K,G=groups(B,A,y)
    n=len(y)
    c=50*np.asarray(d,dtype=np.int64)
    sign=2*np.asarray(y)-1
    lower=n+1;price=0
    for t in range(1-n,n):
        h=(n-t)//2
        base=h*(t-n+h)+np.minimum(c-t,0).sum()
        g=np.maximum(0,(c-t)*sign)
        s=np.r_[0,np.cumsum(np.sort(g)[::-1])]
        k=max(r,int(np.searchsorted(s,s[r]-base)))
        if k<lower:lower=k;price=t
    assert lower<=original['size']
    lower=max(lower,original['lower'])
    if lower==original['size']:return lower,original['cases']
    def test(S):
        status=[y[i] if i in S else -1 for i in range(n)]
        if auc['margin'](d,status,r,1,100)<=0:return False
        C=fb['compress']([int(v>=.5) for v in B],[int(v>=.5) for v in A],status)
        paths=set(fb['candidates'](C,r))
        return all(fb['slack'](paths,u,v)>0 for u,v in [(1,4),(4,1)])
    order=sorted(range(n),key=lambda i:-(int(c[i])-price)*int(sign[i]))
    best=set(original['cases'])
    for priority in (order,):
        lo,hi=lower,len(best)
        while lo<hi:
            k=(lo+hi)//2
            if test(set(priority[:k])):hi=k
            else:lo=k+1
        if lo<len(best):best=set(priority[:lo])
    # Delete whole chain tails by binary search in two orders.
    if len(best)>lower:
        for chain in sorted(G,key=len):
            selected=[i for i in chain if i in best]
            lo=max(0,len(selected)+lower-len(best));hi=len(selected)
            while lo<hi:
                m=(lo+hi)//2
                if test(best-set(selected[m:])):hi=m
                else:lo=m+1
            best.difference_update(selected[lo:])
    assert lower<=len(best) and test(best)
    return lower,sorted(best)
