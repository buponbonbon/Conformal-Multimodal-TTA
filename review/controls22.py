# RUN 490b Retry transient download failures before hashing, same protocol.
# RUN 490 Four external score-based adaptations on frozen 37-task roster, crossed with switching.
from grid21 import *
from scipy.spatial.distance import cdist
from scipy.special import entr
manifest=pd.read_csv('results/E481b/manifest.csv').set_index('source')
def orders(S,o,c):
    h=np.flatnonzero(o==0)
    X=S.T
    p=X.mean(1)
    H=lambda z:entr(z)+entr(1-z)
    mi=np.maximum(0,H(p)-H(X).mean(1))
    for name,v in [('BALD',mi),('perprice',mi/c)]:
        yield name,2201,h[np.argsort(-v[h],kind='stable')]
    def spread(D,dist,rng=None):
        left=np.ones(len(h),bool);order=[]
        while left.any():
            w=np.where(left,dist,0)
            i=(rng.choice(len(w),p=w/w.sum()) if rng is not None and w.sum()>0 else np.argmax(np.where(left,w,-1)))
            left[i]=False;order.append(h[i])
            dist=np.minimum(dist,D[:,i])
        return np.array(order)
    yield 'Core',2201,spread(cdist(X[h],X[h]),cdist(X[h],X[o>0]).min(1))
    G=(p[h]-(p[h]>=.5))[:,None]*X[h]
    D=cdist(G,G,'sqeuclidean')
    first=np.zeros(len(h));first[np.argmax(np.linalg.norm(G,axis=1))]=np.inf
    for seed in (2201,2202,2203):
        # first center is deterministic, subsequent choices use squared distances
        j=np.argmax(first)
        weights=D[:,j].copy()
        rng=np.random.default_rng(seed)
        chosen=[j]
        while len(chosen)<len(h):
            weights[chosen]=0
            i=rng.choice(len(h),p=weights/weights.sum()) if weights.sum()>0 else min(set(range(len(h)))-set(chosen))
            chosen.append(i);weights=np.minimum(weights,D[:,i])
        yield 'BADGE',seed,h[chosen]
        keys=np.random.default_rng(seed).exponential(size=len(h))/np.maximum(H(p[h]),1e-12)
        yield 'Entropy',seed,h[np.argsort(keys,kind='stable')]
class Order(Strong):
    def pick(self,y,s,b,arm):
        ok=(s[self.order]==0)&(self.c[self.order]<=b)
        return int(self.order[np.argmax(ok)]) if ok.any() else super().pick(y,s,b,arm)
    def oracle_pf(self,y,s,b):
        return super().oracle_pf(y,s,b) if self.guard else 10000
def one(item):
    n,raw=item
    if isinstance(raw,str):
        import subprocess
        raw=subprocess.check_output(["curl","-fsSL","--retry","5","--retry-all-errors",f"https://media.githubusercontent.com/media/EpistasisLab/pmlb/master/datasets/{n}/{n}.tsv.gz"])
    assert hashlib.sha256(raw).hexdigest()==manifest.loc[n,'hash']
    df=pd.read_csv(io.BytesIO(gzip.decompress(raw)),sep='\t').drop_duplicates()
    target=df.pop('target')
    S,z=fit(df,(target==target.mode().iloc[0]).astype(int).values,2101)
    rows=[]
    for a,b in cases(S,z,2101):
        args=a.d,a.o,a.c,a.e,a.r
        bp=check(Strong(*args),b,z,'B')[0]
        for name,seed,order in orders(S,a.o,a.c):
            assert np.array_equal(np.sort(order),np.flatnonzero(a.o==0))
            t=Order(*args);t.order=order
            v=[]
            for t.guard in [False,True]:
                s=t.run(z,b,'B')
                assert np.isin(s-a.o,[0,1]).all() and (s-a.o)@a.c<=b
                l,h=bounds(t.d,z,s,t.e,t.r)
                assert sum((l>0)|(h<=0))==t.val(z,s)
                v.append(t.val(z,s))
            assert v[1]>=v[0]
            rows.append([n,a.e,a.r,b,bp,name,seed,*v])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    rows=[]
    with Pool(2) as cpu, ThreadPoolExecutor(6) as net:
        for g in cpu.imap(one,net.map(fetch,manifest.index)):
            rows.extend(g);print(g[0][0])
    x=pd.DataFrame(rows,columns='source e r budget bp method seed plain guarded'.split())
    old=pd.read_csv('results/E481b/cells.csv')
    assert len(x)==len(x.merge(old,validate='many_to_one'))==3996
    x.to_csv(out/'controls.csv',index=False)
    print('PASS 3996 order cases, matched B+, no own-reference loss')
