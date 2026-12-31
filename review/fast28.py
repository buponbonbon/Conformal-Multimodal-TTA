import numpy as np
def ranks(x):
    a=np.sort(x,axis=1)
    return np.array([np.searchsorted(t,z)+np.searchsorted(t,z,side='right') for t,z in zip(a,x)])
def contrast(x):
    r=ranks(x)
    return r[::2]-r[1::2]
def fast(d,y,used):
    n=len(y);p=int(y.sum())
    t=1-2*y
    a=50*(d*y).sum(1)-p*(n-p)
    delta=50*d*t+(2*p-n)*t+1
    single=a[:,None]+delta
    bad=((single>0)!=(a[:,None]>0))&~used
    hits=bad.sum(0)
    now=int((~bad.any(1)).sum())
    yes=now+(bad&(bad.sum(1)[:,None]==1)).sum(0)
    lo=single.copy();hi=single.copy()
    for sign in [-1,1]:
        ok=(t==sign)&~used
        if not ok.any():continue
        for mul,target in [(1,lo),(-1,hi)]:
            z=np.where(ok,mul*delta,10**16)
            idx=z.argmin(1);r=np.arange(len(d))
            best=z[r,idx]
            z[r,idx]=10**16
            second=z.min(1)
            v=np.broadcast_to(best[:,None],d.shape).copy()
            v[r,idx]=second
            target[:]=mul*np.minimum(mul*target,mul*(single+2*sign*t)+v)
    no=((lo>0)|(hi<=0)).sum(0)
    return now,yes,no,hits
def slow(d,y,used):
    n=len(y);t=1-2*y;p=int(y.sum())
    a=50*(d*y).sum(1)-p*(n-p)
    delta=50*d*t+(2*p-n)*t+1
    s=a[:,None]+delta
    bad=((s>0)!=(a[:,None]>0))&~used
    yes=[];no=[]
    for i in np.flatnonzero(~used):
        z=used.copy();z[i]=True
        yes.append((~bad[:,~z].any(1)).sum())
        pairs=s[:,i,None]+delta[:,~z]+2*t[i]*t[~z]
        no.append(((pairs>0)==(s[:,i,None]>0)).all(1).sum())
    return np.array([yes,no])
def simulate(d,y0,answer,c,b,arm):
    y=y0.copy();used=np.zeros(len(y),bool)
    span=np.abs(d).sum(0)
    _,_,_,hits=fast(d,y,used)
    order=np.lexsort((np.arange(len(y)),-span,-hits))
    prefix=order[:b//2]
    used[prefix]=True;y[prefix]=answer[prefix];cash=b-c[prefix].sum()
    ref=fast(d,y,used)[0];blocked=0
    while cash>=2 and not used.all():
        v,u,w,h=fast(d,y,used)
        allowed=~used
        if arm=='safe':
            blocked+=int(((np.minimum(u,w)<ref)&allowed).any())
            allowed&=np.minimum(u,w)>=ref
        if not allowed.any():break
        rank=order if arm=='static' else np.lexsort((np.arange(len(y)),-span,-h,-u-w))
        i=rank[allowed[rank]][0]
        used[i]=True;y[i]=answer[i];cash-=c[i]
        if arm=='safe':assert fast(d,y,used)[0]>=ref
    assert cash>=0
    if len(y)==64:
        p=int(y.sum());w=np.vstack([y,y^np.eye(64,dtype=int)[~used]])
        counts=w.sum(1);verdict=50*d@w.T>counts*(64-counts)
        assert fast(d,y,used)[0]==int((verdict.all(1)==verdict.any(1)).sum())
    return int(ref),fast(d,y,used)[0],int(used.sum()),blocked
