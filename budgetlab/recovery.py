from envelope import sandwich,contrasts,verdict,np,Path,csv,sys
from multiprocessing import Pool
import time,json
def load(path,m):
    data=np.load(path);y=data['z'][:1024]
    S=data['S'][-1,:,:1024]
    return contrasts(S,[(i,(i+1)%20) for i in range(0,20,20//m)]),y
def search(d,y,b,method):
    start=time.process_time()
    G,H,M=sandwich(d,y,b)
    if method=='loose':H=M+(verdict(d,y)>0)*(len(y)-b)**2
    m,n=G.shape
    need=G.sum(1)-H
    scale=np.maximum(1,G.sum(1))
    order=np.argsort(need/scale)
    rows=[];lo=-1;hi=m;proof=[];cache=set()
    def test(idx):
        nonlocal lo,rows
        z=np.full(n,-1);z[idx]=y[idx]
        score=np.count_nonzero(verdict(d,z))
        if score>lo:lo=score;rows=idx.tolist()
    for i in range(1,m+1):
        test(np.argsort(-(G[order[:i]]/scale[order[:i],None]).sum(0))[:b])
    def impossible(J):
        if J in cache:return True
        if method=='individual' and len(J)>1:return False
        A=G[list(J)];h=need[list(J)]
        base=scale[list(J)]
        w=np.ones(len(J))
        for _ in range(1 if method in ('individual','uniform','normalized') else (16 if early else 128)):
            v=w if method=='uniform' else w/base
            p=np.rint(1000000*v/v.max()).astype(np.int64)
            gain=p@A
            idx=np.argpartition(-gain,b)[:b]
            if gain[idx].sum()<p@h:
                if len(J)>1:
                    for j in np.argsort(p*base):
                        tmp=gain-p[j]*A[j]
                        if np.partition(tmp,n-b)[:n-b].sum()>p@(A.sum(1)-h)-p[j]*(A[j].sum()-h[j]):
                            gain=tmp;p[j]=0
                proof.append([[int(j) for j,v in zip(J,p) if v],p[p>0].tolist()]);cache.add(J)
                return True
            if early or _%4==0:test(idx)
            diff=(h-A[:,idx].sum(1))/base
            if diff.max()<=0:break
            w*=np.exp((4 if early else 8)*diff);w/=w.max()
        return False
    early=True
    live=[j for j in order if not impossible((j,))]
    hi=len(live)
    def visit(J,k,t):
        if len(J)+len(live)-k<t:return True
        if time.process_time()-start>=0.3:return False
        if len(J)>=2 and impossible(J):return True
        if len(J)==t:return False
        return visit(J+(live[k],),k+1,t) and visit(J,k+1,t)
    while hi>lo and visit((),0,hi):hi-=1
    early=False
    masks=np.arange(1<<m,dtype=np.int32)
    sizes=np.zeros(1<<m,dtype=np.int8)
    for i in range(m):sizes[1<<i:2<<i]=sizes[:1<<i]+1
    while hi>lo and time.process_time()-start<2:
        active=masks[sizes==hi]
        blocked=0
        while len(active) and time.process_time()-start<2:
            while blocked<len(proof) and len(active):
                mask=sum(1<<i for i in proof[blocked][0])
                active=active[(active&mask)!=mask]
                blocked+=1
            if not len(active):break
            k=active[0]
            J=tuple(i for i in range(m) if k>>i&1)
            if not impossible(J):break
        if len(active):break
        hi-=1
    if hi>lo and time.process_time()-start<2:
        candidates=masks[sizes==hi]
        for J,_ in proof:
            mask=sum(1<<i for i in J)
            candidates=candidates[(candidates&mask)!=mask]
        rng=np.random.default_rng(23601)
        for k in rng.permutation(candidates):
            if hi==lo or time.process_time()-start>=2:break
            J=[j for j in range(m) if k>>j&1]
            T=G[J]/scale[J,None]
            target=(G[J].sum(1)-M[J])/scale[J]
            w=np.ones(len(J))/len(J)
            for t in range(120):
                score=w@T
                idx=np.argpartition(-score,b)[:b]
                diff=target-T[:,idx].sum(1)
                if t%6==0 or max(diff)<0.001:test(idx)
                if hi==lo or time.process_time()-start>=2:break
                w*=np.exp(10*diff/(1+t/12));w/=w.sum()
    assert lo<=hi
    return dict(lo=lo,hi=hi,rows=rows,proof=proof,cpu=time.process_time()-start)
def worker(task):
    path,m=task;d,y=load(path,m)
    out=[]
    for method in ['recovery']:
        result=search(d,y,716,method)
        out.append([path.stem,m,method,result['lo'],result['hi'],len(result['proof']),round(result['cpu'],4)])
        Path('results/E236/'+path.stem+'_'+str(m)+'_'+method+'.json').write_text(json.dumps(result,default=int)+'\n')
    return out
if __name__=='__main__':
    with Pool(3) as pool,open('results/E236/run.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('name m method lo hi proofs cpu'.split())
        for part in pool.imap(worker,[(p,m) for m in (10,20) for p in sorted(Path('/tmp/trajectories194').glob('*.npz'))]):
            w.writerows(part);f.flush()
