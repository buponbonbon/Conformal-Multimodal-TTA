# RUN 382 All plans and outcomes on 32 tied panels. Compare static, adaptive minimax and retrospective nested optima.
import sys,csv
from functools import lru_cache
from nested import *
from scipy.stats import rankdata
sys.path.insert(0,'v7')
from native7 import compile_oracle
def minimax(flags,O,visible,c,e,r):
    """flags[z,j] is public predicate table. No hidden archive passed."""
    n=len(c);full=(1<<n)-1
    assert visible&~O==0
    ids=np.arange(1<<n)
    pop=np.array([i.bit_count() for i in ids])
    fees=np.array([sum(t for i,t in enumerate(c) if a>>i&1) for a in ids])
    static=np.full(len(ids),flags.shape[1],int)
    B=sum(c)+1
    @lru_cache(None)
    def visit(a,x):
        diff=ids^x
        feasible=(pop[diff&(O|a)]<=e)&(pop[diff&O&a]<=r)
        value=int((flags[feasible]==flags[x]).all(0).sum())
        static[a]=min(static[a],value)
        best=np.full(B-fees[a],value)
        for i,t in enumerate(c):
            bit=1<<i
            if a&bit:continue
            z=visit(a|bit,x)
            if not bit&O:z=np.minimum(z,visit(a|bit,x|bit))
            best[t:]=np.maximum(best[t:],z)
        return best
    adaptive=visit(0,visible)
    fixed=np.zeros(B,int)
    np.maximum.at(fixed,fees,static)
    return np.maximum.accumulate(fixed),adaptive,fees
if __name__=='__main__':
    gen=np.random.default_rng(382);scan=compile_scan();old=compile_oracle()
    z=np.arange(256)[:,None]>>np.arange(8)&1
    rows=[];count=0
    for trial in range(32):
        scores=gen.integers(4,size=(4,2,8))
        ranks=(2*rankdata(scores,axis=2)).astype(int)
        d=ranks[:,0]-ranks[:,1]
        y,o=gen.integers(2,size=(2,8));c=gen.integers(1,5,size=8)
        def wins(a):return ((z@((a[:,None]>a).astype(int)+(a[:,None]>=a)))*(1-z)).sum(1)
        raw=np.array([50*(wins(a)-wins(b))-z.sum(1)*(8-z.sum(1)) for a,b in scores]).T
        curves={}
        for e in (1,2,3):
            for r in (0,1):
                fixed,adaptive,fees=minimax(raw>0,int(o@(1<<np.arange(8))),int((o*y)@(1<<np.arange(8))),c,e,r)
                best=np.zeros_like(fixed)
                values=[]
                for i,a in enumerate(z):
                    s=o+a
                    ok=((z!=y)@(s>0).astype(int)<=e)&((z!=y)@(s==2).astype(int)<=r)
                    l,h=scan(d,y,s,e,r)
                    assert np.array_equal(l,raw[ok].min(0)) and np.array_equal(h,raw[ok].max(0))
                    if not r:assert np.array_equal([l,h],old(d,y,s,e)[0])
                    v=int(((l>0)|(h<=0)).sum());values.append(v)
                    best[fees[i]]=max(best[fees[i]],v);count+=1
                best=np.maximum.accumulate(best)
                assert best[-1]==values[-1]
                assert (fixed<=adaptive).all() and (adaptive<=best).all() and fixed[-1]==adaptive[-1]
                k=np.array([fixed,adaptive,best])
                assert (np.diff(k)>=0).all()
                for prev in [(e-1,r),(e,r-1)]:
                    if prev in curves:assert (k<=curves[prev]).all()
                curves[e,r]=k
                rows.extend((trial,e,r,b,*v) for b,v in enumerate(k.T))
    with open('results/E'+sys.argv[1]+'/exact.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('trial e r budget fixed adaptive archive'.split());w.writerows(rows)
    print('PASS',count,'plans',len(rows),'budgets, adaptive strict gains',sum(x[-2]>x[-3] for x in rows))
