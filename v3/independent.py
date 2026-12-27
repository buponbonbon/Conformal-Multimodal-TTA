# RUN 286c Check 2376 LP-augmented cells independently, including integer weights and witnesses, subset propagation via independent enumeration.
from data import *
from auditcheck import verify
from engine import archive,solve,exclusions,table,upper,lower
from scipy.stats import rankdata
from itertools import accumulate
def replay():
    def curves(k):
        with open('results/E'+k+'/curve.csv') as f:
            return {(r['source']+'_'+r['split']+'_10',int(r['budget'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
    base=curves('270b')
    target=curves('286b')
    total=0
    for name,s,y,d,v1 in panels(10):
        a=archive(s,y,10)
        p=solve(a,10,8)
        verify(a,p)
        rows,added=json.loads(Path('/tmp/'+name+'refine.json').read_text())
        q=dict(p,rows=rows,lo=lower(1024,rows))
        verify(a,q)
        ranks=(2*rankdata(s,axis=1)).astype(np.int64)
        delta=ranks[::2]-ranks[1::2]
        pos=int(y.sum())
        test=50*(delta@y)-pos*(1024-pos)
        losses=np.maximum(0,(1024-2*pos-50*delta)*(1-2*y)*np.where(test>0,1,-1)[:,None])
        dead=np.full(1024,-1)
        for mask,b in p['cuts']:dead[mask]=b
        for mask,b,w in added:
            J=[i for i in range(10) if mask>>i&1]
            assert len(w)==len(J) and 1<=min(w)<=max(w)<=1000000 and 0<=b<1024
            h=0
            for i,v in zip(J,w):
                margin=abs(int(test[i]))-int(test[i]>0)
                j=0
                if test[i]>0:
                    for t in (0,1):
                        costs=sorted(int(x) for x in losses[i,y==t] if x>0)[:1024-b]
                        for k,acc in enumerate(accumulate(costs),1):
                            if acc<=margin+k*k:j=max(j,k)
                h+=v*(margin+j*j)
            assert sum(sorted(map(int,np.array(w)@losses[J]))[:1024-b])>h
            dead[mask]=max(dead[mask],b)
            total+=1
        for c in range(1,1024):
            dead[c]=max([dead[c]]+[dead[c^(1<<j)] for j in range(10) if c>>j&1])
        for b in GRID:
            l,h=base[name,b]
            l=max(l,p['lo'][b],q['lo'][b])
            h=min(h,max(i.bit_count() for i in range(1024) if dead[i]<b))
            assert (l,h)==target[name,b] and l<=h
    print('PASS 2376 composite bounds independently reconstructed, additional LP cuts',total)
if __name__=='__main__':replay()
