import numpy as np
from scipy.stats import rankdata
from itertools import product

def truth(B,A,Z,caps,only_auc=False):
    # One row per completed table. Minimum feasible edit cost to break the margin.
    n=len(B)
    d=(2*(rankdata(B)-rankdata(A))).astype(int)
    p=Z.sum(1)
    def prefix(x):
        return np.column_stack([np.zeros(len(Z),int),np.sort(x)[:,:max(caps)].cumsum(1)])
    remove=prefix(np.where(Z,-d,n*3))
    add=prefix(np.where(Z,n*3,d))
    s=Z@d
    if not only_auc:
        b=(B>=.5).astype(int);a=(A>=.5).astype(int)
        assert min(sum(a),sum(b))>0
        g=np.eye(4,dtype=int)[2*b+a]
        pos=Z@g;neg=g.sum(0)-pos
        tb=Z@b;ta=Z@a
    cost=np.full(len(Z),n+1)
    for k in range(max(caps)+1):
        if not (cost>k).any():break
        for i in range(k+1):
            j=k-i
            valid=(p>=i)&(n-p>=j)
            q=p-i+j
            bad=50*(s+remove[:,i]+add[:,j])<=q*(n-q)
            if not only_auc:
                for u in [1,4]:
                    U=u*q+(5-u)*sum(b);W=u*q+(5-u)*sum(a)
                    # Per-positive coefficients 0,-U,W,W-U sorted by model totals.
                    order=[1,0,3,2] if sum(a)>=sum(b) else [1,3,0,2]
                    delta=tb*W-ta*U
                    for T,h,seq,sign in [(pos,i,order[::-1],-1),(neg,j,order,1)]:
                        left=h
                        for t in seq:
                            take=np.minimum(left,T[:,t])
                            delta+=sign*take*((t//2)*W-(t%2)*U)
                            left=left-take
                    bad|=500*delta<=U*W
            cost[valid&bad&(cost>k)]=k
    return np.array([cost>r for r in caps])

if __name__=='__main__':
    from oracle import brute
    from pathlib import Path
    rng=np.random.default_rng(13000)
    Z=np.array(list(product([0,1],repeat=7)))
    S=np.array(list(product([-1,0,1],repeat=7)))
    ok=((S[:,None]<0)|(S[:,None]==Z)).all(2)
    for _ in range(40):
        B,A=rng.integers(0,5,(2,7))/4
        B[0]=A[1]=1
        d=rankdata(B)-rankdata(A)
        g=2*(B>=.5)+(A>=.5)
        high=ok.copy();low=ok.copy()
        for i,j in product(range(7),repeat=2):
            if g[i]==g[j] and (d[i],i)>(d[j],j):
                free=(S[:,i]<0)&(S[:,j]<0)
                high&=~(free[:,None]&(Z[:,i]<Z[:,j]))
                low&=~(free[:,None]&(Z[:,i]>Z[:,j]))
        for r,t in enumerate(truth(B,A,Z,range(8))):
            a,f=brute(B,A,Z,r)
            assert np.array_equal(t,a&f)
            assert np.array_equal((high&t).any(1),(ok&t).any(1))
            assert np.array_equal((low&~t).any(1),(ok&~t).any(1))
    Path('results/E130/test.txt').write_text('40 x 2187 x 8 states agree on both extrema and full truth.\n')
