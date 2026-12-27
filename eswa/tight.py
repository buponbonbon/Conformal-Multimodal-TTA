import numpy as np,csv
from pathlib import Path
from scipy.stats import rankdata
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from math import ceil
# Capped dual of a necessary sign-attack cover over the union of requested labels.
def cover(S,y,certificate=None):
    n=len(y);p=int(y.sum())
    D=(2*(rankdata(S[:,1:],axis=2)-rankdata(S[:,:1],axis=2))).reshape(-1,n).astype(np.int64)
    ok=50*(D@y)>p*(n-p)
    # For each target, use an adverse completion z_base; on reviewed rows use y.
    # Its prevalence ranges over [l,h]. Bound M(z) above by chord or below by tangent.
    A=[];rhs=[]
    for d,passed in zip(D,ok):
        if passed:
            base=(d<0).astype(int)
            lo=int((base*y).sum());hi=int(np.maximum(base,y).sum())
            coef=50*d+lo+hi-n
            goal=1+lo*hi
        else:
            coef=n-2*p-50*d
            base=(coef<0).astype(int)
            goal=-p*p
        A.append(coef*(y-base))
        rhs.append(goal-int(coef@base))
    A=np.array(A);rhs=np.array(rhs)
    lp=linprog(np.ones(n),A_ub=-csr_matrix(A),b_ub=-rhs,bounds=(0,1),method='highs')
    assert lp.success
    scale=10**10
    w=[max(0,round(-z*scale)) for z in lp.ineqlin.marginals]
    # Python arbitrary precision to avoid rounded LP or overflow influencing the result.
    gain=sum(v*int(r) for v,r in zip(w,rhs))
    penalty=sum(max(0,sum(v*int(r) for v,r in zip(w,col))-scale) for col in A.T)
    lower=max(0,(gain-penalty+scale-1)//scale)
    if certificate is not None:certificate.update(weights=w,scale=scale,lower=lower)
    return lower
def brute_test():
    rng=np.random.default_rng(19901)
    for _ in range(100):
        S=rng.integers(0,6,(3,4,8));y=rng.integers(0,2,8)
        y[0]=1;y[1]=0
        Z=(np.arange(256)[:,None]>>np.arange(8))&1
        r=rankdata(S,axis=2);d=2*(r[:,1:]-r[:,:1]).reshape(-1,8)
        p=Z.sum(1)
        T=50*(Z@d.T)>p[:,None]*(8-p[:,None])
        ref=T[(y*(1<<np.arange(8))).sum()]
        diff=(Z[(T!=ref).any(1)]!=y).astype(int)
        opt=Z[((Z@diff.T)>0).all(1)].sum(1).min()
        assert cover(S,y)<=opt
if __name__=='__main__':
 brute_test()
 with open('results/E200/bounds.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['source','first','all'])
  for file in sorted(Path('/tmp/trajectories194').glob('*.npz')):
    a=np.load(file);S=a['S'];y=a['z']
    w.writerow([file.stem,cover(S[:1],y),cover(S,y)]);f.flush()
