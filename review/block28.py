# RUN 525c Crossing-pair graph for batches preserving named verdicts.
from fast28 import *
import itertools
rng=np.random.default_rng(5253)
tests=chunks=nontrivial=0
for trial in range(250):
    n=8;X=rng.integers(4,size=(8,n));y=rng.integers(2,size=n)
    d=contrast(X)
    t=1-2*y;p=int(y.sum());f=50*d@y-p*(n-p);g=50*d*t+(2*p-n)*t+1
    stable=((f[:,None]+g>0)==(f[:,None]>0)).all(1)
    def direct(z):
        a=np.sign(X[:,z==1][:,:,None]-X[:,z==0][:,None,:]).sum((1,2))
        return 50*(a[::2]-a[1::2])>z.sum()*(n-z.sum())
    original=direct(y)
    bad=np.zeros((n,n),bool)
    for i,j in itertools.combinations(range(n),2):
        z=y.copy();z[[i,j]]^=1
        bad[i,j]=bad[j,i]=np.any((direct(z)!=original)&stable)
    sparse=np.zeros_like(bad)
    for k in np.flatnonzero(stable):
        worst={}
        for sign in [-1,1]:
            group=np.flatnonzero(t==sign)
            if len(group):worst[sign]=group[np.argmax(g[k,group]*(1-2*int(f[k]>0)))]
        for i in range(n):
            for j in worst.values():
                if i==j:continue
                if (f[k]+g[k,i]+g[k,j]+2*t[i]*t[j]>0)!=(f[k]>0):sparse[i,j]=sparse[j,i]=True
    def closure(a):
        b=a|np.eye(n,dtype=bool)
        for j in range(n):b|=b[:,j,None]&b[None,j,:]
        return b
    reach=closure(sparse)
    assert np.array_equal(reach,closure(bad))
    chunks+=int(any(1<k<n for k in reach.sum(1)))
    for a in itertools.product((False,True),repeat=n):
        s=np.array(a)
        via=not reach[s][:,~s].any()
        # Both single flips and zero flips preserve the initial stable directions.
        oracle=all(not bad[i,j] for i in np.flatnonzero(s) for j in np.flatnonzero(~s))
        assert via==oracle
        tests+=1
        nontrivial+=int(via and not s.all() and bad[s].any())
print('PASS',tests,'subsets;',chunks,'panels with proper nontrivial blocks;',nontrivial,'proper batches containing unsafe singletons')
