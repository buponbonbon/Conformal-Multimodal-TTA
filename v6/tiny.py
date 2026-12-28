# RUN 343 A-D exact multicover, interval explanations, every completion and subset, and parallel overlap search. GATES seed 341.
from robust import *
from screen6 import review
from concurrent.futures import ThreadPoolExecutor
from scipy.stats import rankdata
from pathlib import Path
import json,sys
def cases():
    rng=np.random.default_rng(341)
    for i in range(40):
        yield rng.integers(3,size=(4,2,7)),rng.integers(2,size=7),rng.integers(1,5,size=7)
def direct(s,z):
    def wins(a):
        cmp=(a[:,None]>a).astype(int)*2+(a[:,None]==a)
        return ((z@cmp)*(1-z)).sum(1)
    pos=z.sum(1)
    return np.array([50*(wins(a)-wins(b))-pos*(len(a)-pos) for a,b in s]).T
def solve(s,y,c,e):
    n=len(y);m=len(s)
    ids=np.arange(1<<n)
    sets=ids[:,None]>>np.arange(n)&1
    fee=sets@c
    full=direct(s,sets)
    ranks=(2*rankdata(s,axis=-1)).astype(int)
    d=ranks[:,0]-ranks[:,1]
    # Direct comparison oracle, no rank identity.
    distance=sets@(sets!=y).T
    safe=distance<=e
    mask=[]
    for a,valid in zip(sets,safe):
        low,high=extremes(d,y,a.astype(bool),e)
        assert np.array_equal(low,full[valid].min(0)) and np.array_equal(high,full[valid].max(0))
        mask.append(int(((low>0)|(high<=0))@(1<<np.arange(m))))
    mask=np.array(mask)
    total=int(c.sum())
    infinity=total+1
    costs=[];witness=[];rounds=[];logs=[]
    owner=int(y@(1<<np.arange(n)))
    # Partition by recipient comparison. Each wrong verdict supplies a valid master constraint.
    flipped=(full>0)!=(full[owner]>0)
    for group in range(1<<m):
        J=np.flatnonzero(group>>np.arange(m)&1)
        bad=np.flatnonzero(flipped[:,J].any(1))
        candidates=np.ones(len(ids),bool)
        cuts=[]
        while candidates.any():
            chosen=int(np.where(candidates,fee,infinity).argmin())
            violated=bad[distance[chosen,bad]<=e]
            if not len(violated):break
            wrong=int(violated[np.argmin((sets[violated]!=y).sum(1))])
            edge=wrong^owner
            cuts.append(edge)
            candidates &= distance[:,wrong]>e
            assert not candidates[chosen]
        cost=int(fee[chosen]) if candidates.any() else infinity
        # Check objective against independent exhaustive subset oracle.
        oracle=fee[(mask&group)==group]
        assert cost==min(oracle,default=infinity)
        costs.append(cost);witness.append(chosen if candidates.any() else None)
        rounds.append(len(cuts));logs.append(cuts)
    best=[]
    for b in range(total+1):
        z=max(j.bit_count() for j,v in enumerate(costs) if v<=b)
        assert z==max(int(t).bit_count() for t in mask[fee<=b])
        best.append(z)
    explain=[]
    for g in range(1,1<<m):
        deleted=[g^(1<<j) for j in range(m) if g>>j&1]
        left=max(costs[t] for t in deleted)
        right=costs[g]-1
        for b in range(total+1):
            feasible=mask[fee<=b]
            oracle=not np.any((feasible&g)==g) and all(np.any((feasible&t)==t) for t in deleted)
            assert oracle==(left<=b<=right)
        if left<=right:
            assert all(witness[t] is not None and fee[witness[t]]<=left and mask[witness[t]]&t==t for t in deleted)
            explain.append([g,left,right])
    return dict(costs=costs,witness=witness,edges=logs,intervals=explain,frontier=best)
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    packets=[]
    with ThreadPoolExecutor(1) as pool:
        pending=pool.submit(review)
        for s,y,c in cases():
            batch=[solve(s,y,c,e) for e in range(3)]
            for a,b in zip(batch,batch[1:]):
                assert all(x>=z for x,z in zip(a['frontier'],b['frontier']))
            packets.extend(batch)
        (out/'prior.json').write_text(json.dumps(pending.result(),indent=2))
    (out/'packets.json').write_text(json.dumps(packets,separators=(',',':')))
    print('maximum master cuts',max(len(z) for p in packets for z in p['edges']))
    print('PASS 15360 observed sets, 1920 group costs, budgets',sum(len(p['frontier']) for p in packets),'minimal intervals',sum(len(p['intervals']) for p in packets))
