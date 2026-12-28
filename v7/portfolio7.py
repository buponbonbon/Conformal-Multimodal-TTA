import sys
sys.path.insert(0,'v6')
from live import *
from fixed import bundle
from native7 import compile_oracle
from functools import lru_cache
BUDGETS=[0,8,16,32,64,128,256]
ERRORS=[1,5,10]
def instances():
    rng=np.random.default_rng(369)
    anchors=bundle()
    for name,s,y,d,o in panels(10):
        if name in anchors:o=anchors[name]['anchor']
        O=np.zeros(len(y),int);O[o['rows']]=1
        assert O.sum()<=716
        c=np.where(O,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        yield name,d,y,O,c
def run(scan,d,y,O,c,e,budgets=BUDGETS,matched=False):
    n=len(y)
    def evaluate(state):
        vals,w=scan(d,y,state,e)
        p=w.sum(2)
        assert np.all(((w!=y)&(state==1)).sum(2)<=e) and not np.any((w!=y)&(state==2))
        assert np.array_equal(vals,50*(w*d).sum(2)-p*(n-p))
        return ((vals[0]>0)|(vals[1]<=0)),vals
    current,v=evaluate(O)
    sign=verdict(d,y)
    G,_,h=sandwich(d,y,0)
    # Margin required to rescue each failed comparison. Sort by pooled
    # directional losses relative to shortfall, adjusted for row prices.
    deficit=np.where(sign>0,1-v[0],v[1]).clip(1)
    scale=np.maximum(G.max(1),1)
    weights=(~current)/np.maximum(deficit,scale)
    score=weights@G
    review=np.minimum(G/scale[:,None],1)**4
    review=(~current)@review
    def order(value,ids):
        return ids[np.argsort(-value[ids],kind='stable')]
    buys=np.flatnonzero(1-O);checks=np.flatnonzero(O)
    seq=[order(score/c,buys),order(review/c,checks)]
    banks=[(i,*seq) for i in [0,1,2,3,4]]
    if matched:banks.extend([(0,seq[0],order(review,checks)),(4,order(score,buys),seq[1]),(4,order((~current)@(G/scale[:,None])/c,buys),seq[1])])
    @lru_cache(None)
    def score_set(rows):
        state=O.copy();state[list(rows)]+=1
        return int(evaluate(state)[0].sum())
    def candidate(b,ratio,a,r):
        x=b*ratio//4
        A=a[c[a].cumsum()<=x];R=r[c[r].cumsum()<=b-x]
        selected=tuple(sorted(map(int,np.r_[A,R])))
        fee=int(c[list(selected)].sum())
        assert fee<=b and len(set(selected))==len(selected)
        return (score_set(selected),-fee,selected)
    ceiling=evaluate(O+1)[0].sum()
    best=[(int(current.sum()),0,())]*len(banks)
    for b in budgets:
        for j,plan in enumerate(banks):
            best[j]=max(best[j],candidate(b,*plan))
        joint=max(best[:5])
        pure=max(best[0],best[4],*best[5:])
        assert joint[0]<=ceiling and pure[0]<=ceiling
        yield b,best[4],best[0],joint,pure,int(ceiling)
def report(rows,es,seed):
    delta=defaultdict(lambda:np.zeros(len(es),int))
    for name,e,b,buy,review,joint,pure,*_ in rows:
        delta[name.rsplit('_',2)[0]][es.index(e)]+=joint-pure
    mat=np.array(list(delta.values()))
    ci=np.percentile(mat[np.random.default_rng(seed).integers(len(mat),size=(10000,len(mat)))].mean(1),[2.5,97.5],axis=0)
    print('sources',len(mat),'CI per source',ci.tolist())
    print('PASS' if min(ci[0])>0 else 'HOLD','joint minus pure',mat.sum(0).tolist())
def bench(matched):
    out=Path('results/E'+sys.argv[1])
    scan=compile_oracle();rows=[]
    with open(out/'curve.csv','w') as f,open(out/'plans.jsonl','w') as g:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('panel errors budget buy review joint pure ceiling spent purchases reviews'.split())
        for name,d,y,O,c in instances():
            for e in ERRORS:
                prev=-1
                for b,a,r,j,p,h in run(scan,d,y,O,c,e,matched=matched):
                    assert j[0]>=prev
                    prev=j[0]
                    R=int(O[list(j[2])].sum())
                    row=[name,e,b,a[0],r[0],j[0],p[0],h,-j[1],len(j[2])-R,R]
                    rows.append(row);w.writerow(row)
                    if not matched:print(json.dumps([name,e,b,j[2]]),file=g)
    assert len(rows)==756
    report(rows,ERRORS,369)
