# RUN 368 Exact mixed-action planner, exhaustive direct AUROC, native witnesses, cost frontier and synergy. Zero discrepancies.
from planner import *
from native7 import compile_oracle
from pathlib import Path
import sys,json
rng=np.random.default_rng(368);scan=compile_oracle()
out=Path('results/E'+sys.argv[1])
hits=[];cells=0
for trial in range(32):
    pairs=rng.integers(0,4,(4,2,8))
    p=dict(labels=rng.integers(2,size=8).tolist(),known=rng.integers(2,size=8).tolist(),cost=rng.integers(1,6,size=8).tolist(),pairs=pairs.tolist(),errors=0)
    z=np.arange(256)[:,None]>>np.arange(8)&1
    def wins(a):return ((z@((a[:,None]>a).astype(int)+(a[:,None]>=a)))*(1-z)).sum(1)
    raw=np.array([50*(wins(a)-wins(b))-z.sum(1)*(8-z.sum(1)) for a,b in pairs]).T
    before=None
    for e in range(3):
        p['errors']=e
        d,y,O,c,_=parse(p)
        plans,fees,good=options(p)
        res=solve(p)
        for i,A in enumerate(plans):
            state=A+O
            ok=(((z!=y)@(state==2).astype(int))==0)&(((z!=y)@(state==1).astype(int))<=e)
            lo=raw[ok].min(0);hi=raw[ok].max(0)
            v,w=scan(d,y,state,e)
            ids=w@(1<<np.arange(8))
            assert ok[ids].all() and np.array_equal(raw[ids,np.arange(4)],v)
            assert np.array_equal(v,[lo,hi]) and np.array_equal((lo>0)|(hi<=0),good[i])
        assert np.all(good<=good[-1])
        for name,path in res.items():
            allowed={'buy':plans@O==0,'review':plans@(1-O)==0,'joint':fees>=0}[name]
            for b,(v,fee,i) in enumerate(path):
                assert i==min(np.flatnonzero(allowed&(fees<=b)),key=lambda j:(-good[j].sum(),fees[j],j))
                assert fee==fees[i]<=b and v==good[i].sum()
                assert (not b or v>=path[b-1][0]) and (before is None or v<=before[name][b][0])
                cells+=1
        for b,(v,fee,i) in enumerate(res['joint']):
            if v>max(res['buy'][b][0],res['review'][b][0]):
                hits.append((v-max(res['buy'][b][0],res['review'][b][0]),trial,b,dict(p)))
        before=res
assert hits
gain,trial,b,p=max(hits,key=lambda x:x[0])
(out/'example.json').write_text(json.dumps(p))
print('example',trial,b,gain)
print('PASS 24576 plans, 196608 extrema, policy cells',cells,'strict gains',len(hits))
