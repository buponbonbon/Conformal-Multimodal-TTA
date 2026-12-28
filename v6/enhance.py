# RUN 342 Adaptive FAIL tangents, PASS conditional chords and swap proposals. All E334 open cells. Verify rows and integer residuals.
from live import *
import ctypes as ct,subprocess,tempfile
from time import perf_counter
def setup(tmp):
    so=tmp+'/hunt.so'
    subprocess.run(['g++','-O3','-shared','-fPIC','v4/swap.cpp','-o',so],check=True)
    fun=ct.CDLL(so).hunt
    fun.restype=ct.c_double
    fun.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int]
    return fun
def search(D,y,b,effort):
    n=len(y);r=n-b;p=int(y.sum())
    s=verdict(D,y)
    A,R,h=sandwich(D,y,b)
    raw=s[:,None]*(50*D+2*p-n)*(2*y-1)
    T=np.zeros(len(D),int)
    tangents=[]; seen=set()
    for it in range(6 if effort else 2):
        g=np.maximum(0,raw-2*s[:,None]*T[:,None]*(2*y-1))
        margin=h-s*T*T
        for j in np.flatnonzero(s<0):
            key=(int(j),int(T[j]))
            if T[j] and key not in seen:
                tangents.append(key);seen.add(key)
                A=np.vstack((A,g[j]));R=np.r_[R,margin[j]]
        lp=linprog(-np.ones(n),A_ub=g,b_ub=margin,bounds=(0,1))
        if not lp.success:break
        pool=np.argsort(lp.lower.marginals+lp.upper.marginals-lp.x)
        if -lp.fun>=r-1:
            a=max(0,r-45);e=min(n,r+45)
            order=np.arange(e-a,dtype=np.int32)
            scale=np.maximum(g.max(1),1)
            X=np.ascontiguousarray((g[:,pool[a:e]]/scale[:,None]).T)
            Y=np.ascontiguousarray((margin-g[:,pool[:a]].sum(1))/scale)
            hunt(X.ctypes.data,Y.ctypes.data,len(order),len(D),order.ctypes.data,r-a,34200+it,160000 if effort else 20000)
            pool[a:e]=pool[a+order]
        z=y.copy();z[pool[:r]]=-1
        if np.all(verdict(D,z)):return 'rows',pool[r:].tolist()
        sorted_d=np.sort(s[:,None]*D[:,pool[:r]],axis=1)
        pos=y[pool[r:]].sum()+np.arange(r+1)
        vals=50*((D[:,pool[r:]]@y[pool[r:]])[:,None]*s[:,None]+np.c_[np.zeros(len(D)),sorted_d.cumsum(1)])-s[:,None]*pos*(n-pos)
        new=p-pos[vals.argmin(1)]
        if np.array_equal(new,T):break
        T=new
    # Reuse v4 checker with appended nonpositive verdicts via custom replay.
    q=(raw>0)*(2*y-1)
    steps=[]
    for it in range(4 if effort else 1):
        lp=linprog(-np.ones(n),A_ub=A,b_ub=R,bounds=(0,1))
        if not lp.success:return
        def weights(res):
            v=np.maximum(0,np.rint(-res.ineqlin.marginals*10**9)).astype('int64')
            return v,[[int(j),int(v[j])] for j in np.flatnonzero(v)]
        if -lp.fun<r:
            v,w=weights(lp)
            if np.sort(v@A)[:r].sum()>v@R:return 'cut',[tangents,steps,w]
        if not effort or it==3:return
        batch=[];adds=[];rhs=[]
        for j in np.flatnonzero(s>0):
            bounds=[];proof=[]
            for sign in [-1,1]:
                c=sign*q[j]
                res=linprog(c,A_ub=A,b_ub=R,A_eq=np.ones((1,n)),b_eq=[r],bounds=(0,1))
                if not res.success:return
                v,w=weights(res)
                low=int(np.sort(v@A+10**9*c)[:r].sum()-v@R)
                bounds.append(-((-low)//10**9));proof.append(w)
            u,l=-bounds[0],bounds[1]
            if l>u:return
            adds.append(A[j]-(l+u)*q[j]);rhs.append(int(h[j])-l*u)
            batch.append([int(j),*proof])
        if not adds:return
        steps.append(batch)
        A=np.vstack([A,adds]);R=np.r_[R,rhs]
if __name__=='__main__':
    from audit import validate
    old=read('334')
    out=Path('results/E'+sys.argv[1])
    gaps=[]
    with tempfile.TemporaryDirectory() as tmp,open(out/'proof.jsonl','w') as f,open(out/'curve.csv','w') as g:
        hunt=setup(tmp)
        w=csv.writer(g,lineterminator='\n')
        w.writerow(['name','b','lo','hi'])
        for m in [10,20]:
            for name,y,d,G,H,starts,groups in survivors(m):
                t=perf_counter()
                lo,hi=np.array([old[name,b] for b in GRID]).T
                for i in np.flatnonzero(lo<hi):
                    b=GRID[i]
                    while lo[i]<hi[i]:
                        k=hi[i]
                        masks=groups[k]
                        live=masks[starts[masks]<=b]
                        found=False
                        for mask in live[np.argsort(starts[live])][:10]:
                            J=np.flatnonzero(mask>>np.arange(m)&1).tolist()
                            ans=search(d[J],y,b,len(live)<=5)
                            if ans is None:
                                found=True
                                if len(live)==1:break
                                continue
                            how,obj=ans
                            validate(d[J],y,b,how,obj)
                            print(json.dumps([name,b,J,how,obj]),file=f)
                            if how=='rows':
                                lo[i:]=np.maximum(lo[i:],k);found=True;break
                        if found or len(live)>10:break
                        hi[:i+1]=np.minimum(hi[:i+1],k-1)
                assert min(np.diff(lo))>=0 and min(np.diff(hi))>=0 and min(hi-lo)>=0
                for b,l,u in zip(GRID,lo,hi):
                    gaps.append(u-l);w.writerow([name,b,l,u])
                print(name,round(perf_counter()-t,2),sum(hi>lo),sum(hi-lo))
    print('PASS' if gaps.count(0)>=4705 else 'HOLD','exact',gaps.count(0),'width',sum(gaps))
