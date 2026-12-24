"""Post-hoc lower bound only. Never use the oracle as a prospective rule."""
import sys,json
from pathlib import Path
from itertools import product
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import coo_matrix
from scipy.stats import rankdata
from free import minimum
from replay import load


def solve(d,z):
    q,n=d.shape
    # 1000 times rank difference; positive integer margin iff >=1.
    assert np.allclose(d*10,np.round(d*10),rtol=0,atol=1e-8)
    d=np.rint(d*10).astype(int)
    size=n+q*(n+2)
    lb=np.full(size,-np.inf)
    ub=np.full(size,np.inf)
    lb[:n],ub[:n]=0,1
    rows,cols,vals,rhs=[],[],[],[]
    def add(pairs,b):
        for i,v in pairs:
            rows.append(len(rhs))
            cols.append(i)
            vals.append(v)
        rhs.append(b)
    # symmetry breaking among cases with equal scores and adjudicated truth
    last={}
    for i in range(n):
        key=(*d[:,i],z[i])
        if key in last:add([(i,1),(last[key],-1)],0)
        last[key]=i
    for j,weights in enumerate(d):
        t=n+j*(n+2)
        h=t+1
        lb[t],ub[t]=-10*n,10*n
        for p in range(n+1):
            add([(h,1),(t,-p)],-10*p*(n-p))
        for i,a in enumerate(weights):
            v=h+1+i
            add([(v,1),(i,-max(0,a+10*n)*z[i])],0)
            add([(v,1),(t,1),(i,-max(0,10*n-a)*(1-z[i]))],a)
        add([(h+i,-1) for i in range(n+1)],-1)
    mat=coo_matrix((vals,(rows,cols)),shape=(len(rhs),size)).tocsc()
    binary=np.arange(size)<n
    return milp(binary.astype(float),integrality=binary,bounds=Bounds(lb,ub),
                constraints=LinearConstraint(mat,-np.inf,rhs),
                options={'mip_rel_gap':0,'time_limit':120})


def main():
    rng=np.random.default_rng(3001)
    feasible=0
    for _ in range(30):
        a,b=rankdata(rng.integers(0,5,(2,2,8)),axis=2)
        z=rng.integers(0,2,8)
        d=100*(b-a)
        exact=min((sum(mask) for mask in product((0,1),repeat=8)
                   if minimum(d,np.where(mask,z,-1))[0].min()>0),default=None)
        r=solve(d,z)
        if exact is None:
            assert r.status==2
        else:
            feasible+=1
            assert r.success and abs(r.fun-exact)<1e-6
    print('small feasible',feasible,flush=True)
    _,z,a,b,_=load(Path(sys.argv[1]))
    delta=rankdata(b,axis=1)-rankdata(a,axis=1)
    d=100*np.vstack([delta.mean(0),(delta.sum(0)-delta)/4])
    r=solve(d,z)
    summary=dict(small_feasible=feasible,status=r.message,lower=r.mip_dual_bound,
                 cost=r.fun,gap=r.mip_gap)
    if r.x is not None:
        mask=r.x[:len(z)]>.5
        assert minimum(d,np.where(mask,z,-1))[0].min()>1e-7
        assert abs(mask.sum()-r.fun)<1e-6
        summary['checked']=int(mask.sum())
    print(summary)
    out=Path('results/E030')
    out.mkdir()
    (out/'bound.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__':
    main()
