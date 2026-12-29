# RUN 403 Paired warm correction latency, full packet verification and rejection, exact replanning, 120 events.
from repair import *
from time import perf_counter_ns
sys.path.insert(0,'v9')
from planner import solve,verify
def timed(fn,*args):
    start=perf_counter_ns();v=fn(*args)
    return v,(perf_counter_ns()-start)/1e6
rows=[]
for i,d,y,o,c,F in panels():
    O=int(o@bits);Y=int(y@bits)
    for j in np.flatnonzero(o):
        for a in [255,1<<j]:
            S=(Z[a]+o)>0;R=(Z[a]*o)>0
            delta=ids^Y
            old=(pop[delta&(O|a)],pop[delta&O&a],Z[:,j]!=y[j])
            ops=[(cached,F,*old,2,1),(rebuild,F,y,S,R,j,2,1)]
            result=[timed(*args) for args in ops[::(-1 if len(rows)%2 else 1)]]
            if len(rows)%2:result.reverse()
            assert np.array_equal(result[0][0],result[1][0])
            rows.append([i,j,a,result[0][1],result[1][1]])
assert len(rows)>=100
save('latency','panel row mask cached_ms rebuilt_ms',rows)
gen=np.random.default_rng(403);checks=[]
for i in range(120):
    p=dict(labels=gen.integers(2,size=6).tolist(),known=gen.integers(2,size=6).tolist(),pairs=gen.integers(5,size=(4,2,6)).tolist(),cost=gen.integers(1,5,size=6).tolist(),errors=2,reviewErrors=1)
    curve,t=timed(solve,p)
    obj=dict(input=p,frontier=curve)
    _,v=timed(verify,obj)
    curve['adaptive'][0]+=1
    try:verify(obj)
    except ValueError:pass
    else:raise AssertionError
    checks.append([i,t,v])
save('packets','sample plan_ms verify_ms',checks)
s=np.percentile(np.array(rows)[:,3:],[50,95],axis=0)
print('cached vs fresh ms',s.tolist(),'packet plan verify ms',np.percentile(np.array(checks)[:,1:],[50,95],axis=0).tolist())
gain=1-s[0,0]/s[0,1]
print('PASS' if gain>=.30 else 'HOLD',len(rows),'updates, reduction',round(gain,4),'120 corruptions rejected')
