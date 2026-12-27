from frontier import *
import ctypes as ct
lib=ct.CDLL('/tmp/depth.so').depth
lib.restype=ct.c_long
def run(B,A,s,b,r=0,q=None,fast=True):
    n=len(s);assert n<=512 and r in [0,1] and 1<=b<=min(5,sum(s<0)) and min(max(B),max(A))>=.5
    D=2 if q is None else 4
    q=np.ones(n,dtype='i') if q is None else np.array(q,dtype='i')
    assert q.shape==(n,) and min(q)>0 and max(q)<D
    a=[np.array(x,dtype='i',order='C') for x in [2*(rankdata(B)-rankdata(A)),2*(B>=.5)+(A>=.5),s,q]]
    ct0=ct.c_long()
    v=lib(n,r,*[ct.c_void_p(x.ctypes.data) for x in a],D,int(fast),b,ct.byref(ct0))
    return v,ct0.value
if __name__=='__main__':
    ref={(a['name'],int(a['k'])):int(a['quarters']) for a in csv.DictReader(open('results/E167/bench.csv'))}
    with open('results/E181/depth.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('name k b fast value calls ms rssKiB'.split())
        for n,k,B,A,s in panels():
            for b in range(2,6):
                vals=[]
                for fast in ([1,0] if k<=12 else [1]):
                    start=time.perf_counter()
                    v,c=run(B,A,s,b,fast=fast)
                    ms=1000*(time.perf_counter()-start)
                    w.writerow([n,k,b,fast,v,c,round(ms,4),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]);f.flush()
                    if v>=0:vals.append(v)
                if b==2:vals.append(ref[n,k])
                assert len(set(vals))<=1,(n,k,b,vals)
