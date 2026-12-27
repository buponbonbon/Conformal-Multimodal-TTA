from recovery import search,sandwich,verdict,contrasts,np,time,Pool,Path,json,csv,sys
from checkproof import check
from ortools.linear_solver import pywraplp as lp
from ortools.sat.python import cp_model as cp
from scipy.optimize import milp,Bounds,LinearConstraint
import warnings
def solve(engine,G,h):
    m,n=G.shape
    cost=np.r_[np.zeros(n),-np.ones(m)]
    if engine=='highs':
        mat=np.c_[G,-np.diag(h)]
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',RuntimeWarning)
            r=milp(cost,integrality=1,bounds=Bounds(0,1),constraints=[LinearConstraint(mat,0,np.inf),LinearConstraint(np.r_[np.ones(n),np.zeros(m)],0,716)],options=dict(threads=1,time_limit=2,mip_rel_gap=0.))
        return r.status,None if r.x is None else r.x[:n],None if r.mip_dual_bound is None else -r.mip_dual_bound
    if engine=='sat':
        model=cp.CpModel()
        x=[model.new_bool_var('') for _ in range(n)];z=[model.new_bool_var('') for _ in range(m)]
        model.add(sum(x)<=716)
        for j in range(m):model.add(cp.LinearExpr.weighted_sum(x,G[j].tolist())>=int(h[j])*z[j])
        model.maximize(sum(z))
        s=cp.CpSolver();s.parameters.num_workers=1;s.parameters.max_time_in_seconds=2
        status=s.solve(model)
        if status not in (cp.OPTIMAL,cp.FEASIBLE):return s.status_name(status),None,None
        return s.status_name(status),[s.value(t) for t in x],s.best_objective_bound
    s=lp.Solver.CreateSolver(engine)
    if engine=='SCIP':s.SetNumThreads(1)
    s.SetTimeLimit(2000)
    x=[s.BoolVar('') for _ in range(n)];z=[s.BoolVar('') for _ in range(m)]
    s.Add(sum(x)<=716)
    for j in range(m):
        c=s.Constraint(0,s.infinity());c.SetCoefficient(z[j],-float(h[j]))
        for i in np.flatnonzero(G[j]):c.SetCoefficient(x[i],float(G[j,i]))
    s.Maximize(sum(z))
    status=s.Solve()
    if status not in (lp.Solver.OPTIMAL,lp.Solver.FEASIBLE):return status,None,None
    return status,[v.solution_value() for v in x],s.Objective().BestBound()
def task(t):
    k,sl,m,out=t
    data=np.load('/tmp/scores244/'+k+'.npz');ix=slice(1024*sl,1024*(sl+1))
    S=data['S'][:,ix];y=data['y'][ix]
    d=contrasts(S,[(i,(i+1)%20) for i in range(0,20,20//m)])
    G,H,M=sandwich(d,y,716)
    h=np.maximum(0,G.sum(1)-H)
    scale=np.maximum(1,G.sum(1));order=np.argsort((G.sum(1)-H)/scale)
    seed=0
    for i in range(1,m+1):
        j=order[:i];idx=np.argsort(-(G[j]/scale[j,None]).sum(0))[:716]
        z=np.full(1024,-1);z[idx]=y[idx]
        seed=max(seed,int(np.count_nonzero(verdict(d,z))))
    start=time.monotonic()
    obj=json.loads(json.dumps(search(d,y,716,'recovery'),default=int))
    duration=time.monotonic()-start
    check(S,y,m,'recovery',obj)
    (out/f'{k}_{sl}_{m}.json').write_text(json.dumps(obj)+'\n')
    rows=[[k,sl,m,'recovery',seed,obj['lo'],obj['hi'],round(duration,4),'verified']]
    for engine in ['highs','SCIP','CBC','sat']:
        start=time.monotonic()
        status,x,v=solve(engine,G,h)
        duration=time.monotonic()-start
        l=seed;u=m
        if x is not None:
            x=np.rint(x).astype(int)
            assert x.sum()<=716
            l=max(seed,int(np.count_nonzero(verdict(d,np.where(x,y,-1)))))
        if v is not None and np.isfinite(v):u=min(m,int(np.floor(v+1e-5)))
        assert max(l,obj['lo'])<=min(u,obj['hi']),(t,engine,status,l,u)
        rows.append([k,sl,m,engine,seed,l,u,round(duration,4),status])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    tasks=[(p.stem,s,m,out) for p in sorted(Path('/tmp/scores244').glob('*.npz')) for s in (0,1) for m in (20,10)]
    assert len(tasks)==72
    with Pool(4) as pool,(out/'run.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('source split m method seed lo hi elapsed status'.split())
        for rows in pool.imap_unordered(task,tasks):w.writerows(rows);f.flush()
