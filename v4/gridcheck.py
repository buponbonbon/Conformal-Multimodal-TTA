# RUN 326 Recover every m10 grid endpoint from E286b, saved cuts, E317 and E321. Recover m20 upgrades over E320. No LP solve or refine cache. Require exact CSV equality.
from base import *
from fixed import bundle
from engine import exclusions,table,upper
from collections import defaultdict
anchors=bundle()
saved=json.loads(Path('results/E324/cuts.json').read_text())
for m,old,new,file in [(10, '286b','321','proofs'),(20,'320','322','rows')]:
    def read(k):
        with open('results/E'+k+'/curve.csv') as f:
            return {(r.get('name') or r['source']+'_'+r['split']+'_10',int(r.get('b') or r['budget'])):
                    (int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
    prior=read(old)
    target=read(new)
    packets=defaultdict(list)
    for line in Path('results/E'+new+'/'+file+'.jsonl').read_text().splitlines():
        name,b,j,p=json.loads(line)
        packets[name].append((b,j,p))
    for name,s,y,d,obj in panels(m):
        point=anchors[name]['anchor']['lo'] if name in anchors else obj['lo']
        cuts=exclusions(*table(d,y),10)+[c[:2] for c in saved[name]] if m==10 else []
        lo=np.zeros(1025,int)
        for b,j,p in packets[name]:
            if isinstance(j,list):
                cuts.append([sum(1<<i for i in j),b])
            else:
                z=np.full(1024,-1)
                z[p]=y[p]
                lo[b:]=np.maximum(lo[b:],np.count_nonzero(verdict(d,z)))
        cap=upper(m,1024,cuts) if cuts else [m]*1025
        for b in GRID:
            a,h=prior[name,b]
            expected=max(a,lo[b],point if b>=716 else 0),min(h,cap[b],point if b<=716 else m)
            assert expected==target.pop((name,b)),(name,b,expected)
    assert not target and len(prior)==2376
print('PASS 4752 grid cells reconstructed from baseline tables and verified deltas')
