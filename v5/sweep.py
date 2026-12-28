# RUN 334 Variable-weight subset exclusions, reciprocal pricing and tangent witnesses on both grids. No further tuning of external comparison.
from survivors import *
from time import perf_counter
def separate(live,G,R,b):
    # Subgradient proposals. Exclusion only after an integer order statistic check.
    m=len(G)
    scale=np.maximum(G.sum(1),1)
    for batch in range(0,len(live),128):
        masks=live[batch:batch+128]
        on=(masks[:,None]>>np.arange(m))&1
        v=on.astype(float)
        for it in range(24):
            z=v/scale
            W=np.rint(1e6*z/z.max(1,keepdims=True)).astype('int64')
            cost=W@G
            r=1024-b
            idx=np.argpartition(cost,r-1,axis=1)[:,:r]
            diff=np.take_along_axis(cost,idx,axis=1).sum(1)-W@R
            for i in np.flatnonzero(diff>0):
                J=np.flatnonzero(W[i]).tolist()
                yield J,W[i,J].tolist()
            keep=diff<=0
            if not keep.any():break
            idx=idx[keep]
            v=v[keep]
            selected=np.zeros((len(v),1024))
            np.put_along_axis(selected,idx,1.,axis=1)
            grad=(selected@G.T-R)/scale
            v*=np.exp(np.clip(grad*(10/(1+it*.18)),-6,6))
            v/=v.max(1,keepdims=True)
def tangent(D,y,b):
    sign=verdict(D,y)
    p=y.sum()
    T=np.zeros(len(D),int)
    for it in range(3):
        g=np.maximum(0,sign[:,None]*(50*D+2*p-1024+T[:,None])*(2*y-1))
        h=sign*(50*(D@y)-p*(1024-p))-(sign>0)-sign*(T*T//4)
        lp=linprog(-np.ones(1024),A_ub=g,b_ub=h,bounds=(0,1))
        if not lp.success or -lp.fun<1024-b-12:return
        rows=np.argsort(lp.x)[:b]
        yield rows
        a=np.sort(D[:,np.argsort(lp.x)[b:]]*sign[:,None],axis=1)
        pos=y[rows].sum()+np.arange(1025-b)
        scores=50*((D[:,rows]@y[rows])[:,None]*sign[:,None]+np.c_[np.zeros(len(D)),a.cumsum(1)])-sign[:,None]*pos*(1024-pos)
        T=2*(pos[scores.argmin(1)]-p)
out=Path('results/E'+sys.argv[1])
f=open(out/'delta.jsonl','w')
w=csv.writer(open(out/'curve.csv','w'),lineterminator='\n')
w.writerow(['name','b','lo','hi'])
gaps=[]
for m,src in [(10,'321'),(20,'332')]:
    old=read(src)
    for name,y,d,G,H,starts,groups in survivors(m):
        t=perf_counter()
        lo,hi=np.array([old[name,b] for b in GRID]).T
        before=sum(hi>lo)
        num=0
        for k in range(1,m+1):
            for i in np.flatnonzero((lo<k)&(hi>=k))[::-1]:
                b=GRID[i]
                pool=groups[k]
                live=pool[starts[pool]<=b]
                if not len(live):hi[:i+1]=np.minimum(hi[:i+1],k-1);continue
                if len(live)<3000:
                    for J,v in separate(live,G,H[:,1024-b],b):
                        mask=sum(1<<j for j in J)
                        starts[mask]=b+1
                        print(json.dumps([name,b,J,v]),file=f)
                    live=live[starts[live]<=b]
                num+=len(live)
                for mask in live[np.argsort(starts[live])][:8]:
                    J=np.flatnonzero(mask>>np.arange(m)&1).tolist()
                    A=d[J]
                    for rows in tangent(A,y,b):
                        z=np.full(1024,-1)
                        z[rows]=y[rows]
                        c=np.count_nonzero(verdict(d,z))
                        if c>lo[i]:
                            lo[i:]=np.maximum(lo[i:],c)
                            print(json.dumps([name,b,'rows',rows.tolist()]),file=f)
                        if lo[i]>=k:break
                    if lo[i]>=k:break
                    if len(live)<=8:
                        p=prove(A,y,b,int(len(live)<=2))
                        if p:
                            assert replay(A,y,b,p)
                            starts[mask]=b+1
                            print(json.dumps([name,b,J,dict(chain=p)]),file=f)
                if not np.any(starts[live]<=b):hi[:i+1]=np.minimum(hi[:i+1],k-1)
        assert np.all(lo<=hi) and min(np.diff(lo))>=0 and min(np.diff(hi))>=0
        for b,l,u in zip(GRID,lo,hi):
            gaps.append(u-l)
            w.writerow([name,b,l,u])
        print(name,num,round(perf_counter()-t,2),before,sum(hi>lo),sum(hi-lo))
print('PASS' if gaps.count(0)>=4515 else 'HOLD','width',sum(gaps),'exact',gaps.count(0))
