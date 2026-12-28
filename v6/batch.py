# RUN 344 Remove 3000-mask limit. Integer checked residual screening, deeper LP and primal search. Replay all caps and witnesses against E342.
from live import *
import enhance,tempfile
from time import perf_counter
from audit import validate
def separate(live,G,R,b):
    # Subgradient proposals. Exclusion only after an integer order statistic check.
    m=len(G)
    scale=np.maximum(G.sum(1),1)
    for batch in range(0,len(live),128):
        masks=live[batch:batch+128]
        on=(masks[:,None]>>np.arange(m))&1
        v=on.astype(float)
        for it in range(10 if len(live)>3000 else 24):
            z=v/scale
            W=np.rint(1e6*z/z.max(1,keepdims=True)).astype('int64')
            cost=(W.astype(float)@G).astype("int64")
            assert int(G.max())*1000000*m<2**53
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
def previous(name,m,starts,prior):
    for b,J,how,obj in prior[name]:
        if how=='cut':
            mask=sum(1<<j for j in J)
            starts[mask]=max(starts[mask],b+1)
    for j in range(m):
        z=starts.reshape(-1,2,1<<j)
        np.maximum(z[:,0],z[:,1],out=z[:,1])
def run(out):
    old=read('342')
    prior=defaultdict(list)
    for line in open('results/E342/proof.jsonl'):
        name,*rest=json.loads(line);prior[name].append(rest)
    gaps=[]
    with tempfile.TemporaryDirectory() as tmp,open(out/'proof.jsonl','w') as f,open(out/'curve.csv','w') as g:
        enhance.hunt=enhance.setup(tmp)
        w=csv.writer(g,lineterminator='\n')
        w.writerow(['name','b','lo','hi'])
        for m in [20,10]:
            for name,y,d,G,H,starts,groups in survivors(m):
                t=perf_counter()
                lo,hi=np.array([old[name,b] for b in GRID]).T
                if not np.all(lo==hi):previous(name,m,starts,prior)
                sizes=[]
                for i in np.flatnonzero(lo<hi):
                    b=GRID[i]
                    while lo[i]<hi[i]:
                        k=hi[i]
                        masks=groups[k]
                        live=masks[starts[masks]<=b]
                        before=len(live)
                        if before>=10:
                            # Replay by regenerating this deterministic batch on the recorded masks.
                            for J,v in separate(live,G,H[:,1024-b],b):
                                key=sum(1<<j for j in J)
                                starts[key]=max(starts[key],b+1)
                            print(json.dumps([name,b,int(k),'batch',before]),file=f)
                        live=live[starts[live]<=b]
                        sizes.append((before,len(live)))
                        if len(live):
                            merit=(G.sum(1)-H[:,1024-b])/np.maximum(G.sum(1),1)
                            order=np.argsort(((live[:,None]>>np.arange(m))&1)@merit)
                            for mask in live[order[:24]]:
                                J=np.flatnonzero(mask>>np.arange(m)&1).tolist()
                                ans=enhance.search(d[J],y,b,2<=len(live)<=12)
                                if not ans:continue
                                how,obj=ans
                                validate(d[J],y,b,how,obj)
                                print(json.dumps([name,b,J,how,obj]),file=f)
                                if how=='rows':
                                    lo[i:]=np.maximum(lo[i:],k);break
                                starts[mask]=b+1
                            if np.any(starts[live]<=b):break
                        hi[:i+1]=np.minimum(hi[:i+1],k-1)
                assert min(np.diff(lo))>=0 and min(np.diff(hi))>=0 and min(hi-lo)>=0
                for b,l,u in zip(GRID,lo,hi):
                    gaps.append(u-l);w.writerow([name,b,l,u])
                print(name,round(perf_counter()-t,2),sum(hi>lo),sum(hi-lo),sizes)
    print('PASS' if gaps.count(0)>=4705 else 'HOLD','exact',gaps.count(0),'width',sum(gaps))
if __name__=='__main__':run(Path('results/E'+sys.argv[1]))
