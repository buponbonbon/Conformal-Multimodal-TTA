# RUN 359 Locked re-use of E331 tables for new error-aware policy contrast. Same four LP orderings per arm, e=1/2/4 and all 33 even budgets, nondecreasing counts, CI by source. No fresh holdout claim.
import sys
sys.path.insert(0,"v5")
from external import load,sources
from live import *
from net import bounds
from hull import extreme
out=Path('results/E'+sys.argv[1])
hashes={r['source']:r['sha256'] for r in csv.DictReader(open('results/E331/paired.csv'))}
def orders(G,h):
    scale=np.maximum(G.sum(1),1)
    order=np.argsort(-h/scale)
    for k in range(1,5):
        J=order[:k]
        lp=linprog(-np.ones(64),A_ub=G[J],b_ub=np.maximum(h[J],0),bounds=(0,1))
        assert lp.success
        yield np.argsort(lp.x,kind='stable')
def curve(d,y,e,bank):
    val=[]
    for b in range(0,65,2):
        best=0
        for idx in bank:
            mask=np.zeros(64,bool);mask[idx[:b]]=True
            lo,hi=bounds(d,y,mask,e)
            best=max(best,int(np.count_nonzero((lo>0)|(hi<=0))))
        val.append(best)
    assert min(np.diff(val))>=0
    return val
data=[]
with open(out/'tables.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['source','e','budget','nominal','adjusted'])
    for spec in sources:
        name=spec.split()[0]
        if name not in hashes:continue
        d,y,sha=load(spec)
        assert sha==hashes[name]
        G,_,h=sandwich(d,y,0)
        base=list(orders(G,h))
        gains=[]
        for e in (1,2,4):
            adj=list(orders(G,h-np.sort(G)[:,-e:].sum(1)))
            a=curve(d,y,e,base);b=curve(d,y,e,adj)
            gains.append(sum(b)-sum(a))
            for t,l,r in zip(range(0,65,2),a,b):w.writerow([name,e,t,l,r])
        data.append(gains)
        print(name,gains)
assert len(data)==10
ci=np.percentile(np.array(data)[np.random.default_rng(359).integers(10,size=(10000,10))].mean(1),[2.5,97.5],axis=0)
print('CI',ci.tolist())
print('PASS' if min(ci[0])>0 else 'HOLD','differences',np.sum(data,axis=0).tolist())
