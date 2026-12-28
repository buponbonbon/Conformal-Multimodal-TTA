# RUN 321 m10 refine E286b by secant certificates and strict LP witness ordering. Require width <=265 and monotone containment.
from base import *
from engine import table,exclusions
from fixed import bundle
from secant import prove
from checker import replay
with open('results/E286b/curve.csv') as f:
    old={(r['source']+'_'+r['split']+'_10',int(r['budget'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
anchors=bundle()
masks=np.arange(1024)
size=np.array([i.bit_count() for i in range(1024)])
gaps=[]
with open('results/E321/curve.csv','w') as f,open('results/E321/proofs.jsonl','w') as out:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['name','b','lo','hi'])
    for name,s,y,d,obj in panels(10):
        G,H=table(d,y)
        starts=np.zeros(1024,int)
        rows,extra=json.loads(Path('/tmp/'+name+'refine.json').read_text())
        for mask,last,weights in extra:
            jj=np.flatnonzero((mask>>np.arange(10))&1)
            assert min(weights)>0 and sum(sorted(map(int,np.array(weights)@G[jj]))[:1024-last])>sum(int(v)*int(t) for v,t in zip(weights,H[jj,1024-last]))
        for mask,last,*_ in exclusions(G,H,10)+extra:
            starts[mask]=max(starts[mask],last+1)
        for j in range(10):
            block=starts.reshape(-1,2,1<<j)
            np.maximum(block[:,0],block[:,1],out=block[:,1])
        point=anchors[name]['anchor']['lo'] if name in anchors else obj['lo']
        low={}
        high={}
        cap=10
        for b in GRID[::-1]:
            a,h=old[name,b]
            l=max(a,point if b>=716 else 0)
            cap=min(h,cap,point if b<=716 else 10)
            while cap>l:
                alive=np.flatnonzero((size==cap)&(starts<=b))
                if not len(alive):
                    cap-=1
                    continue
                if len(alive)>12:break
                J=np.flatnonzero((int(alive[0])>>np.arange(10))&1)
                A,_,rhs=sandwich(d[J],y,b)
                lp=linprog(-np.ones(1024),A_ub=A,b_ub=rhs,bounds=(0,1))
                if lp.success:
                    idx=np.argsort(lp.x)[:b]
                    z=np.full(1024,-1)
                    z[idx]=y[idx]
                    count=int(np.count_nonzero(verdict(d,z)))
                    if count>l:
                        l=count
                        print(json.dumps([name,b,'rows',idx.tolist()]),file=out)
                        if l>=cap:break
                p=prove(d[J],y,b,1)
                if not p:break
                assert replay(d[J],y,b,p)
                print(json.dumps([name,b,J.tolist(),p]),file=out)
                starts[masks&alive[0]==alive[0]]=b+1
            low[b],high[b]=l,cap
        l=u=0
        for b in GRID:
            l=max(l,low[b])
            assert old[name,b][0]<=l<=high[b]<=old[name,b][1] and u<=high[b]
            u=high[b]
            gaps.append(u-l)
            w.writerow([name,b,l,u])
        print(name,sum(gaps))
print('PASS' if sum(gaps)<=265 else 'HOLD','m10 width',sum(gaps),'exact',gaps.count(0))
