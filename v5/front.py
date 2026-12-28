# RUN 327 Adaptive group LP on open E322 cells. Certify exclusions and rescan rows. Retain only nested improvements.
from common import *
from engine import table,exclusions
from time import perf_counter
old={(r['name'],int(r['b'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(open('results/E322/curve.csv'))}
masks=np.arange(1<<20,dtype=np.int32)
sizes=np.array([i.bit_count() for i in range(len(masks))],np.int8)
groups=[masks[sizes==i] for i in range(21)]
gaps=[]
out=Path('results/E'+sys.argv[1])
f=open(out/'proofs.jsonl','w')
w=csv.writer(open(out/'curve.csv','w'),lineterminator='\n')
w.writerow(['name','b','lo','hi'])
for name,s,y,d,o in panels(20):
    t=perf_counter()
    G,H=table(d,y)
    starts=np.zeros(len(masks),np.int16)
    for mask,b in exclusions(G,H,3):starts[mask]=b+1
    for j in range(20):
        z=starts.reshape(-1,2,1<<j)
        np.maximum(z[:,0],z[:,1],out=z[:,1])
    lo,hi=np.array([old[name,b] for b in GRID]).T
    calls=0
    for k in range(1,21):
        idx=np.flatnonzero((lo<k)&(hi>=k))
        if not len(idx):continue
        pool=groups[k][starts[groups[k]]<=GRID[idx[-1]]]
        for i in idx:
            b=GRID[i]
            if lo[i]>=k:continue
            pool=pool[starts[pool]<=GRID[idx[-1]]]
            for attempt in range(61):
                live=pool[starts[pool]<=b]
                if not len(live):
                    hi[:i+1]=np.minimum(hi[:i+1],k-1)
                    break
                if attempt==60:break
                mask=int(live[np.argmin(starts[live])])
                J=np.flatnonzero(mask>>np.arange(20)&1)
                A=G[J]
                scale=np.maximum(A.sum(1),1)
                need=A.sum(1)-H[J,1024-b]
                lp=linprog(np.ones(1024),A_ub=-A/scale[:,None],b_ub=-need/scale,bounds=(0,1))
                calls+=1
                if not lp.success:break
                v=-lp.ineqlin.marginals/scale
                if v.max()>0:
                    v=np.rint(1e6*v/v.max()).astype('int64')
                    price=v@A
                    end=int(np.searchsorted(np.sort(price)[::-1].cumsum(),int(v@need)))
                    if b<=end<1024:
                        jj=J[v>0].tolist()
                        vv=v[v>0].tolist()
                        assert sum(sorted(map(int,price))[:1024-end])>sum(a*int(H[j,1024-end]) for j,a in zip(jj,vv))
                        print(json.dumps([name,end,jj,vv]),file=f)
                        sub=sum(1<<j for j in jj)
                        free=[1<<j for j in range(20) if not sub>>j&1]
                        ids=np.array([sub],np.int32)
                        for bit in free:ids=np.r_[ids,ids+bit]
                        starts[ids]=np.maximum(starts[ids],end+1)
                        continue
                rows=np.argsort(-lp.x)[:b]
                z=np.full(1024,-1)
                z[rows]=y[rows]
                count=np.count_nonzero(verdict(d,z))
                if count>lo[i]:
                    lo[i:]=np.maximum(lo[i:],count)
                    print(json.dumps([name,b,'rows',rows.tolist()]),file=f)
                break
    assert np.all(lo<=hi) and min(np.diff(lo))>=0 and min(np.diff(hi))>=0
    for b,l,u in zip(GRID,lo,hi):
        gaps.append(u-l)
        w.writerow([name,b,l,u])
    print(name,calls,round(perf_counter()-t,2),sum(hi-lo),sum(hi>lo))
print('m20 width',sum(gaps),'exact',gaps.count(0),'overall',2296+gaps.count(0))
