"""Sparse two-query master, separated by feasible completions. Run one backend per process."""
from frontier import *
from kernel import truth
engine=sys.argv[1]
if engine=='cp':
 from ortools.sat.python import cp_model
elif engine=='mip':import highspy as hs
else:import z3

def master(W,end):
    n=W.shape[1]
    if engine=='cp':
        m=cp_model.CpModel();bit=lambda:m.new_bool_var('');add=m.add
    elif engine=='mip':
        m=hs.Highs();m.setOptionValue('output_flag',False);m.setOptionValue('threads',1)
        bit=m.addBinary;add=m.addConstr
    else:
        m=z3.Optimize();bit=lambda:z3.If(z3.FreshBool(),1,0);add=m.add
    roots=[bit() for _ in range(n)]
    add(sum(roots)==1)
    pairs=[];objective=[]
    for x in range(2):
        for i in range(n):
            children=[]
            for j in np.flatnonzero(W[x,i]):
                y=bit();children.append(y)
                pairs.append((x,i,j,y));objective.append(int(W[x,i,j])*y)
            if children:add(sum(children)<=roots[i])
            if i%8==0 and time.perf_counter()>end:raise TimeoutError
    if not pairs:return []
    if engine=='cp':
        m.maximize(sum(objective));s=cp_model.CpSolver()
        s.parameters.num_workers=1;s.parameters.max_time_in_seconds=max(.001,end-time.perf_counter())
        if s.solve(m)!=cp_model.OPTIMAL:raise TimeoutError
        get=s.value
    elif engine=='mip':
        m.setOptionValue('time_limit',max(.001,end-time.perf_counter()))
        m.maximize(m.qsum(objective))
        if m.getModelStatus()!=hs.HighsModelStatus.kOptimal:raise TimeoutError
        get=m.val
    else:
        m.maximize(z3.Sum(objective));m.set(timeout=max(1,int(1000*(end-time.perf_counter()))))
        if m.check()!=z3.sat:raise TimeoutError
        sol=m.model();get=lambda v:sol.eval(v).as_long()
    return [(x,i,j) for x,i,j,v in pairs if get(v)>.5]
def run(b,a,s):
    n=len(s);rng=np.random.default_rng(17701);call=audit(b,a)
    if sys.argv[2]=='179':
        status=call(s,0)
        if not status&4 or status&8:
            record[:2]=[4*int(not status&4)]*2
            return
    # 256 feasible-candidate draws, using ranks to enrich for positives.
    z=(rng.random((256,n))<(.5+np.linspace(0,.49,256)[:,None]*np.sign(rankdata(b)-rankdata(a)))).astype('i')
    z=z[truth(b,a,z,[0,1])[0].astype(bool)]
    alive=np.ones((2,n,n,2),bool)
    for i in range(n):alive[:,i,i,:]=False
    def cut(row):
        for x in range(2):
            for y in range(2):alive[x,:,:,y]&=~((row==x)[:,None]&(row==y)[None,:])
    for row in z:cut(row)
    if sys.argv[2] in ('178','179'):
        # At each root, per group and second answer, a successful
        # completion at its hardest position makes every easier literal safe.
        d=rankdata(b)-rankdata(a)
        g=2*(b>=.5)+(a>=.5)
        for i in range(n):
            for x in (0,1):
                for y in (0,1):
                    for group in range(4):
                        ids=np.flatnonzero((g==group)&alive[x,i,:,y])
                        if not len(ids):continue
                        j=ids[np.argmin(d[ids]) if y else np.argmax(d[ids])]
                        row=s.copy();row[i]=x;row[j]=y
                        if call(row,0)&4:alive[x,i,ids,y]=False
    while True:
        record[2]+=1
        selected=master(alive.sum(3),end)
        upper=sum(int(alive[x,i,j].sum()) for x,i,j in selected)
        record[1]=upper
        valid=0
        for x,i,j in selected:
            for y in range(2):
                if not alive[x,i,j,y]:continue
                row=s.copy();row[i]=x;row[j]=y
                if not (call(row,0)&4):valid+=1;continue
                for h in rng.permutation(np.flatnonzero(row<0)):
                    row[h]=rng.integers(2)
                    if not call(row,0)&4:row[h]^=1
                assert call(row,0)&4
                cut(row);record[3]+=1
        record[0]=max(record[0],valid)
        if valid==upper:return
signal.signal(signal.SIGALRM,timeout)
ref={a['name']:int(a['quarters']) for a in csv.DictReader(open('results/E167/bench.csv')) if a['k']=='128'}
with open('results/E'+sys.argv[2]+'/'+engine+'.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('name lower upper rounds extraCuts status ms rssKiB'.split())
 for n,k,b,a,s in panels():
    if k!=128:continue
    if sys.argv[2]=='178' and n not in {r['name'] for r in csv.DictReader(open('results/E177/'+engine+'.csv')) if r['status']=='timeout'}:continue
    record=[0,4,0,0];t=time.perf_counter();end=t+10
    signal.alarm(10)
    try:run(b,a,s);status='ok'
    except TimeoutError:status='timeout'
    finally:signal.alarm(0)
    dt=time.perf_counter()-t
    assert record[0]<=ref[n]<=record[1],(n,record,ref[n])
    w.writerow([n,*record,status if dt<=10 else 'timeout',round(dt*1000,3),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]);f.flush()
