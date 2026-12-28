# RUN 324 Independently scan every saved frontier witness by all hidden positive counts. Recheck all secant chains and E286b extra cuts using Python integers. Require no discrepancies.
from base import *
from checker import replay
from scipy.stats import rankdata
from collections import defaultdict
def scan(D,y,S):
    assert len(set(S))==len(S) and all(type(i)==int and 0<=i<len(y) for i in S)
    fixed=(D[:,S]@y[S])[:,None]
    free=np.sort(np.delete(D,S,axis=1),axis=1)
    p=int(y[S].sum())+np.arange(free.shape[1]+1)
    def margin(v):
        return 50*(fixed+np.c_[np.zeros(len(D),int),v.cumsum(1)])-p*(len(y)-p)
    return int(((margin(free).min(1)>0)|(margin(free[:,::-1]).max(1)<=0)).sum())
counts=[0,0,0]
cuts={}
for m,file in [(10,'E321/proofs'),(20,'E322/rows')]:
    packets=defaultdict(list)
    for line in Path('results/'+file+'.jsonl').read_text().splitlines():
        name,b,j,p=json.loads(line)
        packets[name].append((b,j,p))
    for name,s,y,d,obj in panels(m):
        ranks=(2*rankdata(s,axis=1)).astype(np.int64)
        D=(ranks-np.roll(ranks,-1,axis=0))[::20//m]
        assert np.array_equal(D,d)
        if m==10:
            cuts[name]=json.loads(Path('/tmp/'+name+'refine.json').read_text())[1]
            for mask,b,weights in cuts[name]:
                J=[i for i in range(m) if mask>>i&1]
                assert len(J)==len(weights)
                replay(D[J],y,b,[[],list(map(list,enumerate(weights)))])
                counts[2]+=1
        for b,j,p in packets.pop(name,[]):
            assert b in GRID
            if isinstance(j,list):
                assert len(set(j))==len(j) and all(type(i)==int and 0<=i<m for i in j)
                replay(D[j],y,b,p)
                counts[1]+=1
            else:
                assert len(p)==b and scan(D,y,p)>=(1 if j=='rows' else j)
                counts[0]+=1
    assert not packets
Path('results/E324/cuts.json').write_text(json.dumps(cuts))
print('PASS witnesses, chains, LP cuts',*counts)
