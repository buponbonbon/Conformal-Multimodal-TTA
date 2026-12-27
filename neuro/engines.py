from frontier import *
from kernel import truth
from pysat.solvers import Solver
from ortools.sat.python import cp_model
from itertools import combinations,product

def backend(B,A,s,k,engine):
    Z=np.tile(s,(1<<k,1))
    X=(np.arange(1<<k)[:,None]>>np.arange(k))&1
    Z[:,s<0]=X
    bad=X[~truth(B,A,Z,[0,1])[0].astype(bool)]
    clauses=((1-2*bad)*np.arange(1,k+1)).tolist()
    leaves={}
    if engine=='cp':
        model=cp_model.CpModel()
        variables=[model.new_bool_var(str(i)) for i in range(k)]
        model.add_forbidden_assignments(variables,bad.tolist())
        solver=cp_model.CpSolver()
        solver.parameters.num_workers=1
    for i,j in combinations(range(k),2):
        for x,y in product(range(2),repeat=2):
            if engine=='cp':
                model.clear_assumptions()
                model.add_assumptions([variables[i] if x else ~variables[i],variables[j] if y else ~variables[j]])
                status=solver.solve(model)
                assert status in (cp_model.INFEASIBLE,cp_model.OPTIMAL,cp_model.FEASIBLE)
                fail=status==cp_model.INFEASIBLE
            else:
                with Solver(name=engine,bootstrap_with=[[(2*x-1)*(i+1)],[(2*y-1)*(j+1)]]+clauses) as sat:
                    fail=not sat.solve()
            leaves[i,x,j,y]=leaves[j,y,i,x]=int(fail)
    return max(sum(max(sum(leaves[i,x,j,y] for y in range(2)) for j in range(k) if j!=i) for x in range(2)) for i in range(k))
signal.signal(signal.SIGALRM,timeout)
ref={(a['name'],int(a['k'])):int(a['quarters']) for a in csv.DictReader(open('results/E167/bench.csv'))}
with open('results/E'+sys.argv[1]+'/external.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('name k engine value ms rssKiB'.split())
 for n,k,b,a,s in panels():
    if k>12:continue
    for e in ['cadical300','kissat404','cp']:
        t=time.perf_counter()
        signal.alarm(10)
        try:
            v=backend(b,a,s,k,e)
            assert v==ref[n,k],(n,k,e,v,ref[n,k])
        except TimeoutError:v='timeout'
        finally:signal.alarm(0)
        w.writerow([n,k,e,v,round(1000*(time.perf_counter()-t),3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]);f.flush()
