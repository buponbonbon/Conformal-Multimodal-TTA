# RUN 313 Last open panel. Constrained MILP search using fixed PASS tangent and iterative FAIL cuts. Accept only via direct v1 scan.
from base import *
from scipy.optimize import milp,Bounds,LinearConstraint
from time import perf_counter
def run(D,y,method):
    n=len(y);m=len(D);sign=verdict(D,y)
    p=int(y.sum())
    slopes=[{0} for _ in D]
    def forms():
        rows=[];rhs=[]
        for i,T in enumerate(slopes):
            for t in sorted(T):
                c=sign[i]*(50*D[i]+2*p-n+t)
                rows.append(np.maximum(c*(2*y-1),0))
                rhs.append(sign[i]*(t*t//4)+(int(sign[i]>0))-int(np.minimum(c,0).sum())+sign[i]*(p*p+p*t))
        return np.array(rows),np.array(rhs)
    for step in range(20):
        A,h=forms()
        lp=linprog(np.ones(n),A_ub=-A,b_ub=-h,bounds=(0,1))
        if not lp.success:break
        x=lp.x
        print('lp',step,round(lp.fun,5),len(h))
        # Derive a tangent from the relaxed completion.
        changed=False
        for j,row in enumerate(D):
            ids=np.argsort(row*sign[j])
            z=x@y+np.r_[0,(1-x[ids]).cumsum()]
            vals=50*(row@(x*y)+np.r_[0,((1-x[ids])*row[ids]).cumsum()])-z*(n-z)
            a=np.argmin(vals*sign[j])
            t=int(round(z[a]-p))
            if sign[j]<0 and 2*t not in slopes[j] and vals[a]>0:
                slopes[j].add(2*t);changed=True
            elif sign[j]>0 and method and step<8:
                k=round(2*(z[a]-p))
                if k not in slopes[j]:slopes[j]={k};changed=True
        if changed and step<9:continue
        if lp.fun>716.000001:break
        ans=milp(np.zeros(n),integrality=1,bounds=Bounds(0,1),
                 constraints=[LinearConstraint(A,h,np.inf),LinearConstraint(np.ones(n),716,716)],
                 options=dict(time_limit=18))
        print('mip',ans.status)
        if ans.x is None:break
        idx=np.flatnonzero(ans.x>.5)
        z=np.full(n,-1);z[idx]=y[idx]
        live=verdict(D,z)==0
        if not live.any():return idx.tolist()
        for j in np.flatnonzero(live):
            assert sign[j]<0
            row=D[j];k=int(y[idx].sum())
            a=np.sort(row[z<0])[::-1]
            t=k+np.arange(len(a)+1)
            v=50*(row[idx]@y[idx]+np.r_[0,a.cumsum()])-t*(n-t)
            slopes[j].add(int(2*(t[np.argmax(v)]-p)))
            print('add',j,len(slopes[j]))
for name,s,y,d,obj,groups in residual():
    if not name.startswith('house'):continue
    for method in (1,0):
        rows=run(d,y,method)
        if rows:
            check(s,y,20,'recovery',dict(rows=rows,proof=[],lo=20,hi=20))
            Path('/tmp/v4-house.json').write_text(json.dumps(rows))
            break
    print('PASS witness verified' if rows else 'HOLD no witness from tangent MILP')
