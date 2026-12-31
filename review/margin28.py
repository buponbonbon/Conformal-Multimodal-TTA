from fast28 import *
K=100000
def grid(d,y,u):
    p=int(y.sum());n=len(y)
    t=1-2*y
    a=(d*y).sum(1)
    g=d*t
    def index(s,q):
        den=2*q*(n-q)
        return np.where(den==0,0,-((-K*s)//np.maximum(den,1)))
    mid=index(a,p)
    one=index(a[:,None]+g,p+t)
    def extrema(z,m,sign):
        best=np.where(m,z*sign,10**12)
        i=best.argmin(1);r=np.arange(len(z));v=best[r,i]
        best[r,i]=10**12
        nxt=best.min(1)
        allv=np.broadcast_to(v[:,None],z.shape).copy()
        allv[r,i]=nxt
        return v,allv
    def side(sign):
        v,other=extrema(one,~u,sign)
        now=np.minimum(sign*mid,v)
        yes=np.minimum(sign*mid[:,None],other)
        no=sign*one
        for s in (-1,1):
            _,best=extrema(g,(~u)&(t==s),sign)
            z=sign*index(a[:,None]+g+sign*np.where(best<10**12,best,0),p+t+s)
            no=np.minimum(no,np.where(best<10**12,z,10**12))
        return [now,yes,no]
    def summarize(lo,neg):
        return np.array([2*K*len(d)+(lo+neg).sum(0),len(d)-((lo<=1000)&(-neg>1000)).sum(0)])
    return [summarize(l,h) for l,h in zip(side(1),side(-1))]
def plan(d,y0,ans,c,b,mode):
    y=y0.copy();u=np.zeros(len(y),bool)
    h=fast(d,y,u)[3];span=np.abs(d).sum(0)
    order=np.lexsort((np.arange(len(y)),-span,-h))
    prefix=order[:b//2]
    cash=int(b-c[prefix].sum());u[prefix]=True;y[prefix]=ans[prefix]
    ref=grid(d,y,u)[0];z=ref
    while cash>=2 and not u.all():
        v,a,w=grid(d,y,u)
        assert np.array_equal(z,v)
        ok=~u
        if mode=='safe':ok&=(np.minimum(a,w)>=ref[:,None]).all(0)
        if not ok.any():break
        rank=order if mode=='static' else np.lexsort((np.arange(len(y)),-span,-a[0]-w[0]))
        i=rank[ok[rank]][0]
        z=(w if ans[i]!=y[i] else a)[:,i]
        u[i]=True;y[i]=ans[i];cash-=c[i]
    assert np.array_equal(grid(d,y,u)[0],z) and cash>=0
    assert fast(d,y,u)[0]==z[1]
    if mode=='safe':assert (z>=ref).all()
    return [*ref,*z]
