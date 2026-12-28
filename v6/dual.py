# RUN 354 For unresolved pairs identify slope-specific dual slack, integer residual candidate size and gaps. No solver-only claim.
from partition import *
def boundary(row,r,t):
    a,h=row(0,t)
    U=[0]
    for it in range(20):
        M,V=map(np.array,zip((a,h),*[row(1,u) for u in U]))
        lp=linprog(-np.ones(1024),A_ub=M,b_ub=V,bounds=(0,1))
        v=np.maximum(0,np.rint(-lp.ineqlin.marginals*10**9)).astype('int64')
        cost=v@M
        idx=np.argsort(cost);order=cost[idx]
        gap=int(v@V-order[:r].sum())
        if gap<0:return None
        g=idx[:r]
        vals=[(int(z[g].sum())-h,q) for q in range(-2*r,2*r+1,2) for z,h in [row(1,q)]]
        best,u=max(vals)
        if best<=0 or u in U:break
        U.append(u)
    n=int(((cost>=order[r]-gap)&(cost<=order[r-1]+gap)).sum())
    return gap,n,U,v.tolist(),cost
if __name__=='__main__':
    for name,s,y,d,o in panels(10):
        if name not in ('Higgs_0_10','eye_movements_1_10'):continue
        r=1024-(569 if name.startswith('Higgs') else 702)
        row=forms(d[:2],y)
        ts=list(allowed(row,1024-r))
        print(name,'possible',len(ts))
        # Only inspect slopes not rejected by a shared dual at t=0.
        left=[]
        while ts:
            t=ts[len(ts)//2]
            a,h=row(0,t);b,k=row(1,0)
            lp=linprog(-np.ones(1024),A_ub=[a,b],b_ub=[h,k],bounds=(0,1))
            v=np.rint(-lp.ineqlin.marginals*10**9).astype('int64')
            keep=[]
            for i in ts:
                g,l=row(0,i)
                if np.sort(v[0]*g+v[1]*b)[:r].sum()<=v[0]*l+v[1]*k:keep.append(i)
            if t in keep:
                keep.remove(t)
                res=boundary(row,r,t)
                if res:left.append((t,*res[:2]))
            ts=keep
        print(name,len(left),left[:4],left[-4:])
    print('DONE diagnostic')
