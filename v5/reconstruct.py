# RUN 335 Rebuild v5 from E321/E322. Every witness scanned by sorted completions and each exclusion recalculated from rank losses. Verify all 4752 cells.
from survivors import *
from scipy.stats import rankdata
from engine import upper
def scan(D,y,S):
    assert len(set(S))==len(S) and all(type(i)==int and 0<=i<len(y) for i in S)
    fixed=(D[:,S]@y[S])[:,None]
    free=np.sort(np.delete(D,S,axis=1),axis=1)
    p=int(y[S].sum())+np.arange(free.shape[1]+1)
    def margin(v):
        return 50*(fixed+np.c_[np.zeros(len(D),int),v.cumsum(1)])-p*(len(y)-p)
    return int(((margin(free).min(1)>0)|(margin(free[:,::-1]).max(1)<=0)).sum())
def independent(D,y):
    pos=int(y.sum())
    scores=50*(D@y)-pos*(len(y)-pos)
    gain=np.maximum(0,(len(y)-2*pos-50*D)*(1-2*y)*np.where(scores>0,1,-1)[:,None])
    limits=np.zeros((len(D),len(y)+1),dtype=np.int64)
    for i,row in enumerate(gain):
        h=int(abs(scores[i]))-int(scores[i]>0)
        valid={0}
        if scores[i]>0:
            for t in (0,1):
                total=0
                for k,v in enumerate(sorted(int(x) for x in row[(y==t)&(row>0)]),1):
                    total+=v
                    if total-k*k<=h:valid.add(k)
        j=0
        for r in range(len(y)+1):
            if r in valid:j=r
            limits[i,r]=h+j*j
    return gain,limits
files=['327/proofs','332/delta','334/delta']
data=defaultdict(list)
for file in files:
    for line in open('results/E'+file+'.jsonl'):
        name,b,J,v=json.loads(line)
        data[name].append((file[:3],b,J,v))
target=read('334')
counts=[0]*3
for m,id in [(10,'321'),(20,'322')]:
    old=read(id)
    gaps=[]
    extra=json.loads(Path('results/E324/cuts.json').read_text())
    for name,s,y,d,obj in panels(m):
        ranks=(2*rankdata(s,axis=1)).astype(np.int64)
        D=(ranks-np.roll(ranks,-1,axis=0))[::20//m]
        assert np.array_equal(D,d)
        G,H=independent(D,y)
        cuts=exclusions(G,H,10 if m==10 else 3)
        if m==10:
            cuts.extend([x[:2] for x in extra[name]])
            for line in open('results/E321/proofs.jsonl'):
                key,b,J,v=json.loads(line)
                if key==name and J!='rows':cuts.append([sum(1<<j for j in J),b])
        low=np.zeros(1025,int)
        for src,b,J,v in data.pop(name,[]):
            assert 0<=b<1024
            if J=='rows':
                assert len(v)==b
                low[b:]=np.maximum(low[b:],scan(D,y,v))
                counts[0]+=1
                continue
            assert J==sorted(set(J)) and 0<=min(J)<=max(J)<m
            if src=='332' or isinstance(v,dict):
                assert replay(D[J],y,b,v if src=='332' else v['chain'])
                counts[1]+=1
            else:
                assert len(v)==len(J) and all(type(x)==int and 0<x<=1000000 for x in v)
                cost=np.array(v)@G[J]
                r=1024-b
                assert int(np.partition(cost,r-1)[:r].sum())>sum(int(H[j,r])*a for j,a in zip(J,v))
                counts[2]+=1
            cuts.append([sum(1<<j for j in J),b])
        cap=upper(m,1024,cuts)
        prev=(0,0)
        for b in GRID:
            a,h=old[name,b]
            l,u=target.pop((name,b))
            assert a<=l<=u<=h and prev[0]<=l and prev[1]<=u
            assert max(a,low[b])>=l and min(h,cap[b])<=u,(name,b,l,u,low[b],cap[b])
            prev=(l,u)
            gaps.append(u-l)
    print(m,len(gaps),gaps.count(0),sum(gaps))
assert not target and not data
print('PASS verified witnesses, chains, weighted exclusions',*counts)
