"""Refine only unresolved grid cells. LP is a proposal engine, never a proof."""
from data import *
from engine import table,exclusions,upper,lower
from scipy.optimize import linprog

def refine(d,y,rows,grid,cap=60):
    m,n=d.shape
    G,H=table(d,y)
    masks=np.arange(1<<m)
    size=np.array([x.bit_count() for x in range(1<<m)])
    start=np.zeros(1<<m,int)
    def extend(mask,last):
        sub=masks&mask==mask
        start[sub]=np.maximum(start[sub],last+1)
    for mask,last in exclusions(G,H,m):extend(mask,last)
    extra=[]
    for target in range(1,m+1):
        tested=set()
        for _ in range(cap):
            candidates=np.flatnonzero(size==target)
            allowed=[c for c in candidates if c not in tested]
            if not allowed:break
            c=int(min(allowed,key=lambda z:start[z]))
            b=next((b for b in grid if start[c]<=b and grid[b][0]<target<=grid[b][1]),None)
            if b is None:break
            tested.add(c)
            J=[j for j in range(m) if c>>j&1]
            A=G[J]
            scale=np.maximum(1,A.sum(1))
            need=A.sum(1)-H[J,n-b]
            lp=linprog(np.ones(n),A_ub=-A/scale[:,None],b_ub=-need/scale,bounds=(0,1),method='highs')
            if not lp.success:continue
            w=-lp.ineqlin.marginals/scale
            if w.max()>0:
                w=np.rint(1e6*w/w.max()).astype('int64')
                price=w@A
                # H evaluated at b applies at all larger budgets.
                end=int(np.searchsorted(np.sort(price)[::-1].cumsum(),int(w@need)))
                if b<=end<n:
                    mask=sum(1<<j for j,v in zip(J,w) if v>0)
                    extend(mask,end)
                    extra.append([mask,end,w[w>0].tolist()])
                    assert sum(sorted(map(int,price))[:n-end])>sum(int(v)*int(t) for v,t in zip(w,H[J,n-end]))
            idx=np.argsort(-lp.x,kind='stable')
            l,r=-1,len(rows[target-1])
            def count(k):
                z=np.full(n,-1)
                z[idx[:k]]=y[idx[:k]]
                return np.count_nonzero(verdict(d,z))
            if r and count(r-1)>=target:
                while l+1<r:
                    mid=(l+r)//2
                    if count(mid)>=target:r=mid
                    else:l=mid
                rows[target-1]=idx[:r].tolist()
    return rows,extra

# RUN 286b Exploratory LP at first live budget per mask, 60 calls per cardinality maximum. Same gates 1782 closed and width at most 3691, no holdout tuning.
if __name__=='__main__':
    from time import perf_counter
    with open('results/E285/curve.csv') as f:
        prev={(r['source']+'_'+r['split']+'_10',int(r['budget'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
    gaps=[]
    with open('results/E286b/curve.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source split budget lo hi'.split())
        for name,s,y,d,obj in panels(10):
            t=perf_counter()
            grid={b:prev[name,b] for b in GRID}
            rows=json.loads(Path('/tmp/'+name+'adaptive.json').read_text())
            rows,extra=refine(d,y,rows,grid)
            Path('/tmp/'+name+'refine.json').write_text(json.dumps([rows,extra]))
            for j,S in enumerate(rows):
                z=np.full(1024,-1)
                z[S]=y[S]
                assert np.count_nonzero(verdict(d,z))>=j+1
            l=lower(1024,rows)
            u=upper(10,1024,exclusions(*table(d,y),10)+[x[:2] for x in extra])
            for b,(lo,hi) in grid.items():
                a,h=max(lo,l[b]),min(hi,u[b])
                assert a<=h
                gaps.append(h-a)
                w.writerow([*name.rsplit('_',2)[:2],b,a,h])
            print(name,len(extra),round(perf_counter()-t,3))
    print('PASS' if gaps.count(0)>=1782 and sum(gaps)<=3691 else 'HOLD','width',sum(gaps),'exact',gaps.count(0),'of 2376')
