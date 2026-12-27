# RUN 277c Exploratory rounded tangent LP on residual development cases E277b. Accept only v1-verified row counts. Keep original thresholds.
from data import *
from scipy.optimize import linprog,milp,LinearConstraint,Bounds
from time import perf_counter

def proposal(d,y,J):
    # For a fixed signed slope for each PASS and a growing set of FAIL tangents
    # use fractional max-min then try a binary feasibility solve.
    D=d[J]
    s=verdict(D,y)
    n=len(y)
    p=int(y.sum())
    slopes=[{2*p} for _ in J]
    for step in range(9):
        rows=[];targets=[]
        for j,ks in enumerate(slopes):
            for t in sorted(ks):
                c=4*(50*D[j]+t-n)*s[j]
                rows.append(np.maximum(c*(2*y-1),0))
                targets.append(4*int(s[j]>0)+s[j]*(t*t-t%2)-np.minimum(c,0).sum())
        A=np.array(rows)
        h=np.array(targets)
        scale=np.maximum(1,A.sum(1))
        lp=linprog(np.r_[np.zeros(n),-1],A_ub=np.c_[-A/scale[:,None],np.ones(len(A))],b_ub=-h/scale,
                   A_eq=np.r_[np.ones(n),0][None,:],b_eq=[716],bounds=[(0,1)]*n+[(None,None)])
        if not lp.success:return
        x=lp.x[:n]
        yield np.argsort(-x)[:716]
        if lp.fun<=0 and step in (1,4,8):
            ans=milp(np.zeros(n),integrality=1,bounds=Bounds(0,1),
                     constraints=[LinearConstraint(A,h,np.inf),LinearConstraint(np.ones(n),716,716)],
                     options={'time_limit':.35})
            if ans.x is not None:yield np.argsort(-ans.x)[:716]
        # Optimize tangent on the fractional completion envelope by scanning
        # only prevalence near the relaxed optimizer.
        for j,row in enumerate(D):
            idx=np.argsort(row*s[j])
            t=x@y+np.r_[0,np.cumsum(1-x[idx])]
            v=50*(row@(x*y)+np.r_[0,np.cumsum(row[idx]*(1-x[idx]))])-t*(n-t)
            z=t[np.argmin(v*s[j])]
            if s[j]>0:slopes[j]={round(2*z)}
            else:slopes[j].add(2*round(z))

counts=[]
for m in [10,20]:
    closed=0
    for name,s,y,d,obj in panels(m):
        if obj['lo']==obj['hi']:
            closed+=1
            continue
        old=json.loads(Path('/tmp/'+name+'277b.json').read_text())
        check(s,y,m,'recovery',old)
        if old['lo']==old['hi']:
            closed+=1
            continue
        candidates=[int(x) for x in np.flatnonzero(~blocked(m,old['proof'])) if int(x).bit_count()==old['hi']]
        t=perf_counter()
        for c in candidates[:10]:
            J=[j for j in range(m) if c>>j&1]
            for idx in proposal(d,y,J):
                z=np.full(1024,-1)
                z[idx]=y[idx]
                score=int(np.count_nonzero(verdict(d,z)))
                if score>old['lo']:
                    old.update(lo=score,rows=idx.tolist())
                    check(s,y,m,'recovery',old)
                if old['lo']==old['hi']:break
            if old['lo']==old['hi']:break
        print(name,len(candidates),old['lo'],old['hi'],round(perf_counter()-t,2))
        closed+=old['lo']==old['hi']
    counts.append(closed)
print('PASS' if counts[0]>=35 and counts[1]>=34 else 'HOLD','tangent LP exact',*counts)
