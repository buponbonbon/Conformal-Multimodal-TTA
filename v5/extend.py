# RUN 332 Reconstruct E327 and try LP and secant on surviving groups, including alternative primal orderings. Exact integer validation of new cuts.
from common import *
from engine import table,exclusions,upper
from collections import defaultdict
from time import perf_counter
old={(r['name'],int(r['b'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(open('results/E327/curve.csv'))}
data=defaultdict(list)
for line in open('results/E327/proofs.jsonl'):
    name,b,J,v=json.loads(line)
    data[name].append((b,J,v))
out=Path('results/E'+sys.argv[1])
f=open(out/'delta.jsonl','w')
w=csv.writer(open(out/'curve.csv','w'),lineterminator='\n')
w.writerow(['name','b','lo','hi'])
masks=np.arange(1<<20,dtype=np.int32)
sizes=np.array([i.bit_count() for i in range(len(masks))],np.int8)
groups=[masks[sizes==i] for i in range(21)]
gaps=[]
for name,s,y,d,o in panels(20):
    start=perf_counter()
    G,H=table(d,y)
    _,_,h=sandwich(d,y,0)
    starts=np.zeros(len(masks),np.int16)
    def add(J,b):
        sub=sum(1<<j for j in J)
        ids=np.array([sub],np.int32)
        for j in range(20):
            if not sub>>j&1:ids=np.concatenate((ids,ids+(1<<j)))
        starts[ids]=np.maximum(starts[ids],b+1)
    for mask,b in exclusions(G,H,3):starts[mask]=b+1
    for b,J,v in data[name]:
        if J=='rows':
            assert len(set(v))==len(v)==b
            continue
        assert sum(sorted(map(int,np.asarray(v)@G[J]))[:1024-b])>sum(a*int(H[j,1024-b]) for j,a in zip(J,v))
        sub=sum(1<<j for j in J)
        starts[sub]=max(starts[sub],b+1)
    for j in range(20):
        z=starts.reshape(-1,2,1<<j)
        np.maximum(z[:,0],z[:,1],out=z[:,1])
    lo,hi=np.array([old[name,b] for b in GRID]).T
    calls=0
    for k in range(1,21):
        idx=np.flatnonzero((lo<k)&(hi>=k))
        if not len(idx):continue
        pool=groups[k][starts[groups[k]]<=GRID[idx[-1]]]
        for i in idx[::-1]:
            if lo[i]>=k or hi[i]<k:continue
            b=GRID[i]
            live=pool[starts[pool]<=b]
            blocked=False
            for mask in live[np.argsort(starts[live])][:15]:
                if starts[mask]>b:continue
                J=np.flatnonzero(mask>>np.arange(20)&1).tolist()
                A=G[J]
                calls+=1
                for rhs in [h[J],H[J,1024-b]]:
                    lp=linprog(-np.ones(1024),A_ub=A,b_ub=rhs,bounds=(0,1))
                    if not lp.success or -lp.fun<1024-b:continue
                    rows=np.argsort(lp.x)[:b]
                    z=np.full(1024,-1)
                    z[rows]=y[rows]
                    count=np.count_nonzero(verdict(d,z))
                    if count>lo[i]:
                        lo[i:]=np.maximum(lo[i:],count)
                        print(json.dumps([name,b,'rows',rows.tolist()]),file=f)
                    if lo[i]>=k:break
                if lo[i]>=k:break
                if not blocked:
                    p=prove(d[J],y,b,1 if len(live)<=6 else 0)
                    if p:
                        assert replay(d[J],y,b,p)
                        add(J,b)
                        print(json.dumps([name,b,J,p]),file=f)
                    else:blocked=True
                if blocked and calls>100:break
            if not np.any(starts[live]<=b):hi[:i+1]=np.minimum(hi[:i+1],k-1)
    assert np.all(lo<=hi) and min(np.diff(lo))>=0 and min(np.diff(hi))>=0
    for b,l,u in zip(GRID,lo,hi):
        gaps.append(u-l)
        w.writerow([name,b,l,u])
    print(name,calls,round(perf_counter()-start,2),sum(hi-lo),sum(hi>lo))
print('m20 width',sum(gaps),'exact',gaps.count(0),'overall',2296+gaps.count(0))
