# RUN 278 Prefix per target cardinality with zero reweighting against E270b.
# RUN 279 Add static normalized pair exclusions on the same witnesses.
# RUN 280 Adaptive reweighting around first feasible budgets, 8 updates, static pair bounds.
# RUN 281 Dynamic versus fixed H on identical pair groups, compared after witness enrichment.
# RUN 283 Check each dynamic endpoint against a direct v1 allowance scan over all 36 panels.
# RUN 284 Normalized triples versus dynamic pairs, fixed witnesses.
# RUN 285 All higher orders through ten versus triples, fixed witnesses.
# RUN 286 Compress certified curves to exact breakpoints and restore every cell.
from data import *
from engine import *
from time import perf_counter
k=int(sys.argv[1])
out=Path('results/E'+str(k))
def read(f):
    with open(f) as stream:
        return {(r['source']+'_'+r['split']+'_10',int(r['budget'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(stream)}
base=read('results/E270b/curve.csv')
previous={278:'270b',279:'278',280:'279',281:'280',283:'281',284:'281',285:'284',286:'285'}[k]
old=read('results/E'+previous+'/curve.csv')
cuts_checked=0
records=[]
dur=[]
with (out/'curve.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('source split budget lo hi'.split())
    for name,s,y,d,obj in panels(10):
        t=perf_counter()
        g,H=table(d,y)
        degree=10 if k>=285 else 3 if k==284 else 2
        cuts=exclusions(g,H,degree,k>=281) if k>278 else []
        u=upper(10,1024,cuts)
        cache=Path('/tmp/'+name+'adaptive.json')
        if k<=280:
            rows=witnesses(d,y,g,H,8 if k==280 else 0)
            if k==280:cache.write_text(json.dumps(rows))
        else:rows=json.loads(cache.read_text())
        for count,S in enumerate(rows,1):
            z=np.full(1024,-1)
            z[S]=y[S]
            assert len(S)==len(set(S)) and np.count_nonzero(verdict(d,z))>=count
        l=lower(1024,rows)
        if k==283:
            for mask,end in cuts:
                J=[i for i in range(10) if mask>>i&1]
                scale=np.maximum(1,g[J].sum(1))
                wt=np.maximum(1,np.rint(1e6*scale.min()/scale)).astype(int)
                price=sorted(map(int,wt@g[J]))
                for b in [end,end+1]:
                    allow=sandwich(d,y,b)[1]
                    assert (sum(price[:1024-b])>int(wt@allow[J]))==(b==end)
                cuts_checked+=1
        curve=[]
        for b in GRID:
            a,h=base[name,b]
            low,high=max(a,l[b]),min(h,u[b])
            assert low<=high
            if curve:assert curve[-1][0]<=low and curve[-1][1]<=high
            if k!=280:
                assert low>=old[name,b][0] and high<=old[name,b][1]
            w.writerow([*name.rsplit('_',2)[:2],b,low,high])
            curve.append((low,high))
            records.append(high-low)
        if k==286:
            changes={b:c for i,(b,c) in enumerate(zip(GRID,curve)) if not i or c!=curve[i-1]}
            assert [changes[max(t for t in changes if t<=b)] for b in GRID]==curve
            cuts_checked+=len(changes)
        dur.append(perf_counter()-t)
print('checked cuts or breakpoints',cuts_checked,'max seconds',round(max(dur),4))
width=sum(records)
exact=records.count(0)
prev=sum(h-l for l,h in old.values())
gain=100*(1-width/prev)
passed={278:gain>0,279:gain>0,280:width<=3691 and exact>=1782,281:gain>=10,283:cuts_checked>0,
        284:exact>sum(l==h for l,h in old.values()) and max(dur)<=120,
        285:exact>sum(l==h for l,h in old.values()) and max(dur)<=120,286:cuts_checked<2376}[k]
print('PASS' if passed else 'HOLD','width',width,'exact',exact,'of 2376 reduction %.3f%%'%gain)
