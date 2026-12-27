# RUN 314 Check every E245 anchor and eight refinements then replay E312 in Python integers. Require 35 and 34 exact.
# RUN 315 Random tiny panels seed 315, all budgets, brute completion oracle, forged last multipliers rejected.
from base import *
from checker import replay
from secant import prove
from scipy.stats import rankdata

def review(bundle):
    counts=[]
    total=0
    for m in (10,20):
        exact=0
        for name,s,y,d,orig in panels(m):
            check(s,y,m,'recovery',orig)
            if orig['lo']==orig['hi']:
                exact+=1
                continue
            packet=bundle[name]
            old=packet['anchor']
            check(s,y,m,'recovery',old)
            assert orig['lo']<=old['lo']<=old['hi']<=orig['hi']
            ranks=(rankdata(s,axis=1)*2).astype(np.int64)
            DD=(ranks-np.roll(ranks,-1,axis=0))[::20//m]
            dead=blocked(m,old['proof'])
            for J,proof in packet['secants']:
                assert len(J)==len(set(J)) and all(type(i)==int and 0<=i<m for i in J)
                replay(DD[J],y,716,proof)
                dead[sum(1<<i for i in J)]=True
                total+=1
            for j in range(m):
                step=1<<j
                mat=dead.reshape(-1,2*step)
                mat[:,step:] |= mat[:,:step]
            hi=min(old['hi'],max(int(mask).bit_count() for mask in np.flatnonzero(~dead)))
            assert old['lo']<=hi
            print(name,old['lo'],hi)
            exact+=old['lo']==hi
        counts.append(exact)
    print('PASS' if counts[0]>=35 and counts[1]>=34 else 'HOLD','m10 m20',*counts,'integer exclusions',total)

if __name__=='__main__':
    if sys.argv[1]=='314':
        cuts=json.loads(Path('results/E312/proofs.json').read_text())
        bundle={}
        for name,s,y,d,old,groups in residual():
            if name.startswith('house') and Path('/tmp/v4-house.json').exists():
                old=dict(lo=20,hi=20,rows=json.loads(Path('/tmp/v4-house.json').read_text()),proof=[])
            bundle[name]=dict(anchor=old,secants=cuts.get(name,[]))
        review(bundle)
        Path('results/E314/bundle.json').write_text(json.dumps(bundle,separators=(',',':')))
    else:
        sys.path.insert(0,'v2')
        from E249 import panels as tiny,oracle
        proved=0
        for a in tiny(315,40,7,4):
            costs=oracle(a)
            y=np.array(a['labels'])
            d=contrasts(np.array(a['pairs']).reshape(8,7),[(2*i,2*i+1) for i in range(4)])
            for b in range(8):
                answer=prove(d,y,b,2)
                if answer:
                    assert b<costs[-1]
                    replay(d,y,b,answer)
                    try:replay(d,y,b,[answer[0],[]])
                    except ValueError:pass
                    else:raise AssertionError('forgery accepted')
                    proved+=1
        assert proved
        print('PASS 320 cells integer exclusions',proved,'same count of invalid proofs rejected')
