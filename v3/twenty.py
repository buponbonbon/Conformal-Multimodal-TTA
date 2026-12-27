# RUN 287b Unchanged E287 after resolving module name collision with v1 verify.py.
# RUN 287 Generate independent portable 20-comparison proofs on E244 panels, 66 budgets plus monotone E245 anchor.
# RUN 288 Independent verification of stored witnesses and cuts, replay v1 at 716, compare every bound.
# RUN 289 Timed upper extraction from the same verified cut bank, once per grid versus subset propagation separately at each of 66 budgets.
from data import *
from engine import solve,archive,upper
from auditcheck import verify
from time import perf_counter

def fixed(cuts,b):
    blocked=np.zeros(1<<20,bool)
    for mask,end in cuts:
        if b<=end:blocked[mask]=True
    for j in range(20):
        a=blocked.reshape(-1,2,1<<j)
        a[:,1]|=a[:,0]
    return int(sizes[~blocked].max())

k=int(sys.argv[1][:3])
out=Path('results/E'+sys.argv[1])
tot=np.zeros(2)
sizes=np.zeros(1<<20,dtype='int8')
for i in range(20):sizes[1<<i:2<<i]=sizes[:1<<i]+1
gaps=[]
count=0
with (out/('timing.csv' if k==289 else 'curve.csv')).open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('name independent shared'.split() if k==289 else 'name b lo hi'.split())
    for idx,(name,s,y,d,obj) in enumerate(panels(20)):
        cache=Path('/tmp/'+name+'.proof3')
        if k==287:
            p=solve(archive(s,y,20),3,3)
            cache.write_text(json.dumps(p))
        else:p=json.loads(cache.read_text())
        if k==288:
            verify(archive(s,y,20),p)
            check(s,y,20,'recovery',obj)
        if k==289:
            timings=[0.,0.]
            values=[None,None]
            for mode in (idx%2,1-idx%2):
                t=perf_counter()
                if mode:
                    hi=upper(20,1024,p['cuts'])
                    result=[hi[b] for b in GRID]
                else:result=[fixed(p['cuts'],b) for b in GRID]
                timings[mode]=perf_counter()-t
                values[mode]=result
            assert values[0]==values[1]==[p['hi'][b] for b in GRID]
            tot+=timings
            w.writerow([name,*timings])
            f.flush()
            continue
        count+=len(p['cuts'])
        last=(0,0)
        for b in GRID:
            l=max(p['lo'][b],obj['lo'] if b>=716 else 0)
            h=min(p['hi'][b],obj['hi'] if b<=716 else 20)
            assert last[0]<=l<=h and last[1]<=h
            last=l,h
            gaps.append(h-l)
            w.writerow([name,b,l,h])
if k==289:
    reduction=100*(1-tot[1]/tot[0])
    print('PASS' if reduction>=70 else 'HOLD','upper only %.3fs vs %.3fs reduction %.2f%%'%(*tot,reduction))
else:
    assert len(gaps)==2376
    if k==288:assert (out/'curve.csv').read_bytes()==Path('results/E287b/curve.csv').read_bytes()
    print('PASS 2376 cells m20 width',sum(gaps),'closed',gaps.count(0),'cuts',count)
