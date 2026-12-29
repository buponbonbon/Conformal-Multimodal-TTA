# RUN 404 Exploratory fresh seed and lower noise. Repeat exact solver comparisons at three spend levels.
from tree import *
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import csr_matrix
from ortools.sat.python import cp_model
from time import perf_counter
def matrix(F,y,o,e,r):
    Y=int(y@bits);cuts=[]
    for j in range(4):
        bad=np.flatnonzero((F[ids^Y,j]>0)!=(F[Y,j]>0))
        for t in bad:
            if Z[t]@o>e or np.any((bad[t!=bad]&t)==bad[t!=bad]):continue
            cuts.append((j,t))
    A=np.zeros((2*len(cuts)+1,12+len(cuts)),int)
    for i,(j,t) in enumerate(cuts):
        need=e+1-Z[t]@o
        A[2*i,:8]=Z[t]*(1-o);A[2*i,8+j]=-need;A[2*i,12+i]=need
        A[2*i+1,:8]=Z[t]*o;A[2*i+1,12+i]=-r-1
    return A
def optimize(A,c,b,G):
    A[-1,:8]=-c
    rhs=np.zeros(len(A),int);rhs[-1]=-b
    obj=np.zeros(A.shape[1]);obj[8:12]=-1
    t=perf_counter()
    h=milp(obj,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(csr_matrix(A),rhs,np.inf))
    assert h.success
    hs=perf_counter()-t;t=perf_counter()
    m=cp_model.CpModel();xs=[m.NewBoolVar(str(k)) for k in range(len(obj))]
    for row,v in zip(A,rhs):m.Add(sum(int(row[i])*xs[i] for i in np.flatnonzero(row))>=int(v))
    m.Maximize(sum(xs[8:12]));s=cp_model.CpSolver();s.parameters.num_search_workers=1
    assert s.Solve(m)==cp_model.OPTIMAL
    cs=perf_counter()-t
    best=int(G[Z@c<=b].sum(1).max())
    for a,v in [(np.rint(h.x[:8]).astype(int),-h.fun),(np.array([s.Value(x) for x in xs[:8]]),s.ObjectiveValue())]:
        assert a@c<=b and G[a@bits].sum()==best and abs(v-best)<1e-6
    return best,hs,cs
rows=[]
for i,d,y,o,c,F in panels(404):
    e,r=1,0
    A=matrix(F,y,o,e,r)
    G=good(F,feasible(int(o@bits),int(y@bits),e,r),int(y@bits))
    X,state,actions,opt=model(F,o,y,c,e,r)
    @lru_cache(None)
    def policy(k,a,x,b):
        base,h=state(a,x)
        candidates=[]
        for t,ch in actions(a,x,b):
            v,l=zip(*(state(u,z) for u,z,_ in ch))
            gain=[min(v)-base,sum(v)/len(v)-base,h-sum(l)/len(l)][k]
            candidates.append((gain/t,-t,ch))
        if not candidates:return base
        return min(policy(k,*z) for z in max(candidates,key=lambda z:z[:2])[2])
    for b in (sum(c)//2,3*sum(c)//4,sum(c)):
        best,hs,cs=optimize(A,c,b,G)
        v=opt(0,X,b)[0]
        vals=[policy(k,0,X,b) for k in range(3)]
        assert max(vals)<=v<=best
        rows.append([i,b,best,hs,cs,v,*vals])
save('controls','trial budget archive highs_sec cp_sec minimax greedy voi entropy',rows)
print('PASS 72 matched optima. Blind totals',np.sum(rows,axis=0)[5:].tolist())
