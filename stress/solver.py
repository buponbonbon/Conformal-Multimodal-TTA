from core import *
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
from itertools import product
from math import gcd

def solve(D,y,r,weights,seconds=45):
    # For r=1 either allow one 0->1 or one 1->0. Each network
    # has its own price and maximum loss over eligible selected cases.
    n=len(y)
    low=[0]*n
    high=[1]*n
    I,J,V,B=[],[],[],[]
    def var(l=-np.inf,h=np.inf):
        low.append(l);high.append(h)
        return len(low)-1
    def row(b,*terms):
        for j,v in terms:
            I.append(len(B));J.append(j);V.append(v)
        B.append(b)
    for d,w in zip(D,weights):
        if not passes(d,y,np.ones(n,bool),r,100,w):return dict(status='full fails')
        g=gcd(100,2*w)
        c=d*100//g
        m=2*w//g
        T=m*(n-1)
        for side in range(1+r):
            t=var(-T,T)
            h=var()
            L=var(0)
            for k in range(n+1):row(-m*k*(n-k),(h,1),(t,-k))
            terms=[(h,-1),(L,1)]
            for i,x in enumerate(c):
                v=var()
                terms.append((v,-1))
                A=max(0,x+T)
                C=max(0,T-x)
                row(0,(v,1),(i,-A*y[i]))
                row(x,(v,1),(t,1),(i,-C*(1-y[i])))
                if r and y[i]==side:
                    if side:row(A-x,(L,-1),(t,-1),(i,A))
                    else:row(C+x,(L,-1),(t,1),(i,C))
            row(-1,*terms)
    N=len(low)
    mat=coo_matrix((V,(I,J)),shape=(len(B),N)).tocsc()
    obj=np.r_[np.ones(n),np.zeros(N-n)]
    res=milp(obj,integrality=obj,bounds=Bounds(low,high),constraints=LinearConstraint(mat,-np.inf,B),
             options={'time_limit':seconds,'mip_rel_gap':0.})
    ans=dict(status=res.message,lower=res.mip_dual_bound,gap=res.mip_gap)
    if res.x is not None:
        mask=res.x[:n]>.5
        assert all(passes(d,y,mask,r,100,w) for d,w in zip(D,weights))
        ans.update(images=int(mask.sum()),verified=True)
    return ans

if __name__=='__main__':
    rng=np.random.default_rng(4701)
    tested=feasible=0
    for _ in range(12):
        y=rng.permutation([0,1]*4)
        s=rng.integers(0,5,(3,8))
        s[0]+=rng.integers(0,8)*y
        a=(2*rankdata(s,axis=1)).astype(int)
        D=a[0]-a[1:]
        Z=np.array(list(product(range(2),repeat=8)))
        k=Z.sum(1)
        bad=Z[(100*(Z@D.T).min(1)<=2*k*(8-k))]
        for r in (0,1):
            safe=k[(Z@(bad!=y).T>r).all(1)]
            ans=solve(D,y,r,[1,1])
            assert ans.get('images')==(min(safe) if len(safe) else None)
            tested+=1
            feasible+=int(bool(len(safe)))
    out=dict(tested=tested,feasible=feasible)
    ds,y,s,D=next(cxr())
    for r in (0,1):
        out[f'Kermany{r}']=solve(D,y,r,[1,1])
        print(out,flush=True)
    _,y,d,_=nih()
    full=d.sum(0)
    for name,D,w in [('LOO',[full-d[0],full-d[1]],[4,4]),('mixed',[full,full-d[0]],[5,4])]:
        out[name]=solve(D,y,1,w)
    save(47,out)
