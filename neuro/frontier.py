from oracle import audit,rankdata,np,Path,sys
import csv,time,resource,signal
from functools import cache

def frontier(B,A,s,fast):
    call=audit(B,A)
    status=call(s,0)
    if not status&4 or status&8:return status,4*int(not status&4),1
    ids=np.flatnonzero(s<0)
    if fast:
        d=rankdata(B)-rankdata(A)
        groups=[sorted([i for i in ids if (B[i]>=.5,A[i]>=.5)==(x,y)],key=lambda i:d[i]) for x in [0,1] for y in [0,1]]
    @cache
    def leaf(i,x,j,y):
        s[i],s[j]=x,y
        v=int(not call(s,0)&4)
        s[i]=s[j]=-1
        return v
    @cache
    def branch(i,x):
        if fast:
            js=set()
            for g in groups:
                for j in g[:2]+g[-2:]:
                    if j!=i and (j==g[0] or j==g[-1] or i in (g[0],g[-1])):js.add(j)
        else:js=ids
        return max(sum(leaf(i,x,j,y) if i<j else leaf(j,y,i,x) for y in (0,1)) for j in js if j!=i)
    candidates=set()
    if fast:
        for g in groups:
            if not g:continue
            candidates.add(g[0])
            for threshold in [1,2]:
                l,h=0,len(g)
                while l<h:
                    mid=(l+h)//2
                    if branch(g[mid],0)>=threshold:h=mid
                    else:l=mid+1
                if l<len(g):candidates.add(g[l])
    else:candidates=ids
    v=max(branch(i,0)+branch(i,1) for i in candidates)
    return status,v,1+leaf.cache_info().currsize

def panels():
    for path in sorted([p for i in [165,166] for p in Path('/tmp/E'+str(i)).glob('*.npz') if p.stem!='liver-disorders']):
        with np.load(path) as f:
            for k in [8,12,16,24,32,64,128]:
                s=f['y'].astype('i')
                s[np.random.default_rng(16501).permutation(len(s))[:k]]=-1
                yield path.stem,k,f['B'],f['A'],s

def timeout(*args):raise TimeoutError
if __name__=='__main__':
 from kernel import truth
 signal.signal(signal.SIGALRM,timeout)
 with open('results/E'+sys.argv[1]+'/bench.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('name k method status quarters calls ms rssKiB'.split())
    for idx,(name,k,B,A,s) in enumerate(panels()):
        values=[]
        for fast in ([0,1] if idx%2 else [1,0]):
            t=time.perf_counter()
            signal.alarm(10)
            try:
                st,v,c=frontier(B,A,s.copy(),fast)
                values.append(v)
            except TimeoutError:st=v=c='timeout'
            finally:signal.alarm(0)
            w.writerow([name,k,['all','search'][fast],st,v,c,round((time.perf_counter()-t)*1000,4),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]);f.flush()
        if k==8:
            Z=np.tile(s,(256,1))
            Z[:,s<0]=(np.arange(256)[:,None]>>np.arange(8))&1
            ok=Z[truth(B,A,Z,[0,1])[0].astype(bool)][:,s<0]
            values.append(max(sum(max(sum(int(not ((ok[:,i]==x)&(ok[:,j]==y)).any()) for y in (0,1)) for j in range(8) if i!=j) for x in (0,1)) for i in range(8)))
        assert len(set(values))<=1,(name,k,values)
