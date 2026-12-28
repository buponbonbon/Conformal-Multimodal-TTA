# RUN 351 Complete unresolved pair lifetimes with exact integer PASS slope partition and FAIL tangents. Validate bounds for every slope. Accept only direct scanned witnesses.
from live import *
from audit import validate
from scipy.optimize import milp,Bounds,LinearConstraint
def forms(D,y):
    p=int(y.sum());n=len(y)
    s=verdict(D,y)
    assert s.tolist() in ([1],[1,-1])
    h=s*(50*(D@y)-p*(n-p))-(s>0)
    def row(j,t):
        return np.maximum(0,s[j]*(50*D[j]+2*p-n-t)*(2*y-1)),int(h[j]-s[j]*(t*t//4))
    return row
def allowed(row,b):
    n=1024
    r=n-b
    for start in range(-2*r,2*r+1,200):
        T=list(range(start,min(2*r+1,start+200)))
        A,R=zip(*(row(0,t) for t in T))
        yield from [t for t,diff in zip(T,np.partition(A,r-1,axis=1)[:,:r].sum(1)-R) if diff<=0]
def separate(D,y,b):
    row=forms(D,y)
    live=list(allowed(row,b));r=1024-b
    proof=[]
    while live:
        t=live[len(live)//2]
        A,R=row(0,t)
        if len(D)==1:
            S=np.argsort(A)[r:].tolist()
            validate(D,y,b,'rows',S)
            return 'rows',S
        slopes=[0]
        for _ in range(12):
            M,V=zip((A,R),*[row(1,u) for u in slopes])
            M=np.array(M);V=np.array(V)
            lp=linprog(-np.ones(1024),A_ub=M,b_ub=V,bounds=(0,1))
            if not lp.success:return
            if -lp.fun<r:
                weights=np.maximum(0,np.rint(-lp.ineqlin.marginals*10**9)).astype('int64')
                cost=weights[1:]@M[1:];rhs=weights[1:]@V[1:]
                def excluded(t):
                    g,h=row(0,t)
                    z=weights[0]*g+cost
                    return np.partition(z,r-1)[:r].sum()>weights[0]*h+rhs
                keep=[i for i in live if not excluded(i)]
                if t in keep:return
                proof.append([slopes,weights.tolist()])
                live=keep
                break
            idx=np.argsort(lp.x)
            z=np.full(1024,-1);z[idx[:b]]=y[idx[:b]]
            if np.all(verdict(D,z)):return 'rows',idx[:b].tolist()
            ids=idx[b:];pos=z[z>=0].sum()+np.arange(r+1)
            loss=50*(D[1]@(z==1)+np.r_[0,np.sort(D[1,ids])[::-1].cumsum()])-pos*(1024-pos)
            u=2*int(y.sum()-pos[loss.argmax()])
            if u not in slopes:slopes.append(u);continue
            opt=milp(np.zeros(1024),bounds=Bounds(0,1),integrality=np.ones(1024),constraints=[LinearConstraint(M,-np.inf,V),LinearConstraint(np.ones(1024),r,r)],options={'time_limit':1.})
            if opt.x is not None:
                S=np.flatnonzero(opt.x<.5).tolist()
                z=np.full(1024,-1);z[S]=y[S]
                if len(S)==b and all(verdict(D,z)):return 'rows',S
            return
        else:return
    return 'partition',proof
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    with open(out/'proof.jsonl','w') as f:
        for name,s,y,d,o in panels(10):
            if name not in ['Higgs_0_10','eye_movements_1_10','jannis_1_10']:continue
            D=d[:1] if name.startswith('jannis') else d[:2]
            a,h=-1,1024;proof=None;rows=None
            while a+1<h:
                b=(a+h)//2
                ans=separate(D,y,b)
                if not ans:break
                if ans[0]=='rows':h=b;rows=ans[1];validate(D,y,h,'rows',rows)
                else:a=b;proof=ans[1]
            print(name,a+1,h,len(proof or []))
            print(json.dumps([name,len(D),a,h,proof,rows]),file=f)
    print('DONE inspect threshold widths')
