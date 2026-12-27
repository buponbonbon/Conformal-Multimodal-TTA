import numpy as np
from itertools import product
W=10**10
def ranks(x):
    s=np.sort(x)
    return np.searchsorted(s,x)+np.searchsorted(s,x,side='right')
def contrasts(x,pairs):
    r=np.array([ranks(t) for t in x],dtype=np.int64)
    return np.array([r[i]-r[j] for i,j in pairs])
def demands(d,sign):
    # Unknown class count, d twice the paired midrank difference.
    n=d.shape[1]
    return np.maximum(d,0).sum(1)+np.where(sign>0,1,-(n*n//200))
def dual(d,sign,w):
    # sum of option excesses beyond unit price, one chosen label per reviewed row
    assert d.shape[0]<=10 and d.shape[1]<=4096 and len(w)==len(d)
    assert all(type(t)==int and 0<=t<=2*W for t in w)
    w=np.array(w,dtype=np.int64)
    sign=np.asarray(sign)
    b=demands(d,sign)
    a=d*sign[:,None]
    p=w@np.maximum(a,0);q=w@np.maximum(-a,0)
    price=p+q if not sign.any() else np.maximum(p,q)
    if not sign.any():price=w@np.abs(d)
    # Arbitrary precision sums for large n.
    num=sum(int(i)*int(j) for i,j in zip(w,b))-sum(map(int,np.maximum(price-W,0)))
    return max(0,(num+W-1)//W)
def weights(d,sign):
    from scipy.optimize import linprog
    from scipy.sparse import csr_matrix,eye,hstack,vstack
    n=d.shape[1];m=len(d)
    b=demands(d,sign)
    A=d*sign[:,None]
    # Direct sparse primal with a per-case capacity for two answer options.
    if not sign.any():
        result=linprog(np.ones(n),A_ub=-csr_matrix(abs(d)),b_ub=-b,bounds=(0,1),method='highs')
    else:
        mat=vstack([-csr_matrix(np.hstack([np.maximum(A,0),np.maximum(-A,0)])),hstack([eye(n),eye(n)])])
        result=linprog(np.ones(2*n),A_ub=mat,b_ub=np.r_[-b,np.ones(n)],method='highs')
    if result.status==2:
        # Find a separating direction even if the cover is infeasible.
        c=np.r_[-b,np.ones(n)]
        mat=vstack([hstack([csr_matrix(np.maximum(x,0).T),-eye(n)]) for x in (A,-A)])
        opt=linprog(c,A_ub=mat,b_ub=np.ones(2*n),bounds=[(0,2)]*m+[(0,None)]*n,method='highs')
        if not opt.success:raise RuntimeError(opt.message)
        raw=opt.x[:m]
    else:
        if not result.success:raise RuntimeError(result.message)
        raw=-result.ineqlin.marginals[:m]
    return [round(W*float(min(2,max(0,x)))) for x in raw]
def solve(d):
    signs=[np.zeros(len(d),dtype=int)]+list(map(np.array,product([-1,1],repeat=len(d))))
    proof=[weights(d,s) for s in signs]
    return check(d,proof),proof
def check(d,proof):
    signs=[(0,)*len(d)]+list(product([-1,1],repeat=len(d)))
    assert len(proof)==len(signs)
    values=[dual(d,s,w) for s,w in zip(signs,proof)]
    sorted_gain=np.sort(abs(d),axis=1)[:,::-1].cumsum(1)
    b=demands(d,np.zeros(len(d)))
    single=max(0,max(np.sum(sorted_gain<b[:,None],1)+1-(b<=0)))
    shared=max(single,values[0])
    return tuple(map(int,(single,shared,max(shared,min(values[1:])))))
