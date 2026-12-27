from check import *
import csv,time,signal
def timeout(*args):raise TimeoutError
signal.signal(signal.SIGALRM,timeout)
def replay(S,z,method):
    n=len(z);m=S.shape[1]-1
    seen=np.full(n,-1,dtype='i')
    L=np.zeros(m,dtype='i');U=L.copy();trace=np.zeros(n,dtype='i')
    prev=None;total=0;history=[]
    for t,s in enumerate(S):
        st=time.perf_counter()
        D=np.ascontiguousarray(2*(rankdata(s[1:],axis=1)-rankdata(s[0])),dtype='i')
        stats=np.zeros(2,dtype='i')
        num=lib.replay(n,m,ptr(D),ptr(prev),ptr(z),ptr(seen),ptr(L),ptr(U),method,ptr(trace),ptr(stats))
        elapsed=time.perf_counter()-st;total+=elapsed
        if total>120:raise TimeoutError
        assert num>=0
        p=sum(map(int,z))
        for d,l,h in zip(D,L,U):
            lo,hi=exact(d,seen);v=50*int(d@z)-p*(n-p)
            assert l<=lo<=v<=hi<=h
            assert (l>0)==(v>0) and (h<=0)==(v<=0)
        history.append(tuple(trace[:num]))
        yield [t+1,num,(seen>=0).sum(),*stats,round(elapsed*1000,5),sum(L>0)],history
        prev=D
if __name__=='__main__':
 with open('results/E197/replay.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('source n models method version new cumulative transfers audits ms certified'.split())
    for idx,path in enumerate(sorted(Path('/tmp/trajectories194').glob('*.npz'))):
        data=np.load(path)
        for n in [256,512,1024,2048]:
            for m in [5,10,20]:
                S=data['S'][:,:m,:n];z=data['z'][:n].astype('i')
                traces={}
                for j in range(4):
                    method=(j+idx)%4
                    signal.alarm(120)
                    try:
                        for row,h in replay(S,z,method):
                            w.writerow([path.stem,n,m,['max','sum','normalized','transfer'][method],*row])
                        traces[method]=h
                    except TimeoutError:
                        print('timeout',path,n,m,method,flush=True)
                    finally:signal.alarm(0)
                if 2 in traces and 3 in traces:assert traces[2]==traces[3]
                f.flush()
        print(path.stem,flush=True)
