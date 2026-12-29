import sys,itertools
sys.path[:0]=['v10','v8']
from improve9lib import solve,panels,scan
import numpy as np

def cuts(d,y,o,c,e,r):
    H=np.flatnonzero(o==0);O=np.flatnonzero(o)
    p=int(y.sum());n=len(y);F=50*(d@y)-p*(n-p)
    g=np.maximum(0,np.where(F>0,1,-1)[:,None]*(50*d+2*p-n)*(2*y-1)-(F>0)[:,None]*(len(H)+e))
    a=g[:,H].copy()
    need=a.sum(1)+np.sort(g[:,O],axis=1)[:,::-1][:,:r].sum(1)-abs(F)+(F>0)
    np.put_along_axis(a,np.argsort(-a,axis=1)[:,:e-r],0,axis=1)
    return a,need,c[H]

def cap(a,t,c,B):
    if t<=0:return True
    order=np.argsort(-a*(60//c))
    cost=c[order].cumsum()
    i=cost.searchsorted(B,side='right')
    v=a[order[:i]].sum()
    if i<len(order):
        k=order[i]
        v+=(B-(cost[i-1] if i else 0))*a[k]//c[k]
    return v>=t

def upper12(data,M,B,low=0,weighted=True):
    a,t,c=data
    ids=np.flatnonzero(M)
    if len(ids)<=low:return len(ids)
    # scale by inverse individual fractional marginal recovery at B
    weights=np.ones(len(t),dtype=int)
    if weighted and len(c):
        for j in ids:
            order=np.argsort(-a[j]*(60//c))
            i=min(len(c)-1,c[order].cumsum().searchsorted(B))
            k=order[i]
            weights[j]=max(1,10**6*c[k]//max(1,a[j,k]))
    for size in range(len(ids),low,-1):
        for group in itertools.combinations(ids,size):
            J=list(group)
            if not cap(a[J].sum(0),t[J].sum(),c,B):continue
            if weighted and not cap(weights[J]@a[J],weights[J]@t[J],c,B):continue
            return size
    return low
