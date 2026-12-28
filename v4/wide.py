# RUN 320 m20 cumulative normalized cuts through degree five, unchanged d and y. Compare E288, verify every incremental exclusion by direct residual.
from base import *
from engine import exclusions,upper,table
from fixed import bundle
from time import perf_counter
def upgrade(d,y):
    G,H=table(d,y)
    cuts=exclusions(G,H,5,False)
    # H(0) dominates the allowance for all smaller hidden sets.
    A,R,_=sandwich(d,y,0)
    assert np.array_equal(A,G) and np.array_equal(R,H[:,-1])
    for offset in range(0,len(cuts),256):
        block=cuts[offset:offset+256]
        masks,b=np.array(block).T
        active=(masks[:,None]>>np.arange(20))&1
        scale=np.maximum(A.sum(1),1)
        minimum=np.where(active,scale,10**14).min(1)
        weights=active*np.maximum(1,np.rint(1000000*minimum[:,None]/scale)).astype('int64')
        prices=weights@A
        residual=np.sort(prices,axis=1)[:,::-1].cumsum(1)
        best=np.where(b==0,0,residual[np.arange(len(block)),b-1])
        assert np.all(prices.sum(1)-best>weights@R)
    return upper(20,1024,cuts)
with open('results/E288/curve.csv') as f:
    old={(r['name'],int(r['b'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
anchors=bundle()
gaps=[]
with open('results/E320/curve.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['name','b','lo','hi'])
    for name,s,y,d,obj in panels(20):
        start=perf_counter()
        cap=upgrade(d,y)
        point=anchors[name]['anchor']['lo'] if name in anchors else obj['lo']
        prev=(0,0)
        for b in GRID:
            a,h=old[name,b]
            l=max(a,point if b>=716 else 0)
            u=min(h,cap[b],point if b<=716 else 20)
            assert prev[0]<=l<=u and prev[1]<=u
            prev=l,u
            gaps.append(u-l)
            w.writerow([name,b,l,u])
        print(name,round(perf_counter()-start,3))
print('PASS' if sum(gaps)<=2746 else 'HOLD','m20 width',sum(gaps),'exact',gaps.count(0))
