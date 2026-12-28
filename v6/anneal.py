# RUN 347 Multi-start witness search on remaining groups. Accept direct integer scan only. Freeze all earlier upper endpoints.
from live import *
from audit import validate
from enhance import setup
import tempfile
def hunt_rows(D,y,b,repeat):
    p=int(y.sum());n=len(y);r=n-b
    s=verdict(D,y)
    t=np.zeros(len(D),int)
    best=-1
    for j in range(repeat):
        A=np.maximum(0,s[:,None]*(50*D+2*p-n-2*t[:,None])*(2*y-1))
        R=s*(50*(D@y)-p*(n-p))-(s>0)-s*t*t
        lp=linprog(-np.ones(n),A_ub=A,b_ub=R,bounds=(0,1))
        if not lp.success:return None,best
        best=max(best,-lp.fun)
        pool=np.argsort(lp.lower.marginals+lp.upper.marginals-lp.x)
        if -lp.fun>=r-0.2:
            width=[22,38,65,15,28,90][j%6]
            a=max(0,r-width);end=min(n,r+width)
            order=np.arange(end-a,dtype=np.int32)
            scale=np.maximum(1,A.max(1))
            X=np.ascontiguousarray((A[:,pool[a:end]]/scale[:,None]).T)
            Y=np.ascontiguousarray((R-A[:,pool[:a]].sum(1))/scale)
            hunt(X.ctypes.data,Y.ctypes.data,end-a,len(D),order.ctypes.data,r-a,34700+j,550000)
            pool[a:end]=pool[a+order]
        z=y.copy();z[pool[:r]]=-1
        if all(verdict(D,z)):return pool[r:].tolist(),best
        free=np.sort(s[:,None]*D[:,pool[:r]],axis=1)
        pos=y[pool[r:]].sum()+np.arange(r+1)
        v=50*((D[:,pool[r:]]@y[pool[r:]])[:,None]*s[:,None]+np.c_[np.zeros(len(D)),free.cumsum(1)])-s[:,None]*pos*(n-pos)
        t=p-pos[v.argmin(1)]
        if j==2 and best<r-1:break
    return None,best
old=read('344')
data=defaultdict(list)
for line in open('results/E346/live.jsonl'):
    name,b,k,ids=json.loads(line);data[name].append((b,k,ids))
out=Path('results/E'+sys.argv[1])
gaps=[]
with open(out/'proof.jsonl','w') as f,open(out/'curve.csv','w') as g,tempfile.TemporaryDirectory() as tmp:
    hunt=setup(tmp)
    w=csv.writer(g,lineterminator='\n');w.writerow(['name','b','lo','hi'])
    for m in [10,20]:
        for name,s,y,d,o in panels(m):
            lo,hi=np.array([old[name,b] for b in GRID]).T
            for b,k,ids in data[name]:
                i=GRID.index(b)
                if k<=lo[i] or len(ids)>30:continue
                for mask in ids:
                    J=np.flatnonzero(mask>>np.arange(m)&1).tolist()
                    rows,score=hunt_rows(d[J],y,b,14 if len(ids)<=2 else 3)
                    if rows is not None:
                        validate(d[J],y,b,'rows',rows)
                        print(json.dumps([name,b,J,'rows',rows]),file=f)
                        lo[i:]=np.maximum(lo[i:],k)
                        break
                if len(ids)==1:print(name,b,round(score-(1024-b),4),rows is not None)
            assert min(hi-lo)>=0 and min(np.diff(lo))>=0
            for b,l,h in zip(GRID,lo,hi):
                gaps.append(h-l);w.writerow([name,b,l,h])
print('PASS' if gaps.count(0)>=4705 else 'HOLD','exact',gaps.count(0),'width',sum(gaps))
