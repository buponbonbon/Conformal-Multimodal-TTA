from core import *
from itertools import product

# All arithmetic for rejection is integer. Price scaled to d*50, penalty k(n-k).
class Price:
    def __init__(self,d,y,r):
        self.n=n=len(y)
        self.c=c=d*50
        self.y=y
        k=np.arange(n+1)
        self.k=k
        self.pen=k*(n-k)
        p=np.argmin(prefix(c)-self.pen)
        self.center=n-2*p
        self.enabled=np.ones(n,bool)
        self.enabled[np.argsort(-self.gain(self.center),kind='stable')[:r]]=False

    def gain(self,t):
        return np.maximum(0,(2*self.y-1)*(self.c-t))*self.enabled

    def envelope(self,l,h):
        # upper tangent to concave base at internal price, exact endpoint gains
        m=(l+h)//2
        p=np.argmin(m*self.k-self.pen)
        below=self.c<m
        value=m*p-self.pen[p]+(self.c[below]-m).sum()
        slope=p-below.sum()
        return [(value+slope*(t-m),self.gain(t)) for t in (l,h)]

def exclude(D,y,r,k):
    n=len(y)
    if k>=n:return False,0
    A,B=[Price(d,y,r) for d in D]
    stack=[(1-n,n-1,1-n,n-1)]
    nodes=0
    while stack:
        l,h,u,v=stack.pop()
        nodes+=1
        if nodes>2048:return False,nodes
        # At a surviving price pair both margins must be >=1.
        # One common weight per box suffices to exclude it.
        corners=list(product(A.envelope(l,h),B.envelope(u,v)))
        def reject(w):
            for (a,g),(b,f) in corners:
                vals=w*g+(10-w)*f
                top=np.partition(vals,n-k)[n-k:].sum() if k else 0
                if w*a+(10-w)*b+top>=10:return False
            return True
        if any(reject(w) for w in [5,4,6,3,7,2,8,1,9,0,10]):continue
        if l==h and u==v:return False,nodes
        if h-l>=v-u:
            m=(l+h)//2
            stack.extend([(l,m,u,v),(m+1,h,u,v)])
        else:
            m=(u+v)//2
            stack.extend([(l,h,u,m),(l,h,m+1,v)])
    return True,nodes

def small():
    rng=np.random.default_rng(5501)
    Z=np.array(list(product([0,1],repeat=8)))
    k=Z.sum(1)
    excluded=feasible=0
    for i in range(100):
        y=rng.permutation([0,1]*4)
        s=rng.integers(0,6,(3,8))
        s[0]+=rng.integers(0,10)*y
        a=(rankdata(s,axis=1)*2).astype(int)
        D=a[0]-a[1:]
        bad=Z[(50*(Z@D.T).min(1)<=k*(8-k))]
        r=i%3
        safe=k[(Z@(bad!=y).T>r).all(1)]
        opt=min(safe,default=9)
        feasible+=int(opt<=8)
        for budget in range(8):
            veto,_=exclude(D,y,r,budget)
            if veto:assert budget<opt
            excluded+=veto
    return dict(excluded=excluded,checked=800,feasible=feasible)

def upper(D,y,bp):
    n=len(y)
    a,b=[Price(d,y,0) for d in D]
    g,f=a.gain(a.center),b.gain(b.center)
    best=n
    weight=None
    for w in range(11):
        order=np.argsort(-(w*g+(10-w)*f),kind='stable')
        # At fixed residual cap appending reviews preserves feasibility.
        # Increase cap monotonically until it covers the plan's own floor.
        r=bp*12454//10000
        def test(k):
            mask=np.zeros(n,bool)
            mask[order[:k]]=True
            return all(passes(d,y,mask,r) for d in D)
        for _ in range(15):
            if not test(best-1):break
            l,h=12454,best-1
            while l<h:
                m=(l+h)//2
                if test(m):h=m
                else:l=m+1
            if bp*l//10000<=r:
                r=bp*l//10000
                assert test(l)
                best=l
                weight=w
                break
            r=bp*l//10000
    return dict(images=best,weight=weight,r=best*bp//10000)

if __name__=='__main__':
    out=small()
    _,y,s,D=list(cxr())[1]
    # r=0 lower 12442 implies r>=1, hence k>=12454 and r>=249.
    # k>=14300 gives r>=286, which fails even with all labels reviewed.
    out['excluded_12454_to_14299'],out['nodes']=exclude(D,y,249,14299)
    print(out,flush=True)
    for bp in (10,50,100):
        out[bp]=upper(D,y,bp)
        print(bp,out[bp],flush=True)
    save(55,out)
