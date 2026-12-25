from pathlib import Path
from functools import lru_cache
from kernel import truth
import sys,csv,itertools
exec(Path('neuro/replay.py').read_text().split('def final')[0])
caps=[0,1,2,5,10]
N=8
M=1<<N
bits=np.array([[(j>>i)&1 for i in range(N)] for j in range(M)])
sub=[sum(1<<j for j in range(M) if j>>i&1) for i in range(N)]
def evaluate(T,y,orders):
    # Represent a partial observation by the bitset of consistent truth-table rows.
    groups=[sum(1<<int(j) for j in np.where(T==v)[0]) for v in np.unique(T)]
    root=(1<<M)-1
    mass=[0]*M
    @lru_cache(None)
    def dp(C,mask):
        if any(C&g==C for g in groups):return 0,0,-1
        mass[mask]+=C.bit_count()
        best=(10**9,99)
        worst=N+1
        for i in range(N):
            if not mask>>i&1:
                a=dp(C&~sub[i],mask|1<<i);b=dp(C&sub[i],mask|1<<i)
                best=min(best,(C.bit_count()+a[0]+b[0],i))
                worst=min(worst,1+max(a[1],b[1]))
        return best[0],worst,best[1]
    e,mx,idx=dp(root,0)
    @lru_cache(None)
    def fixed(mask):
        if not mass[mask]:return 0,[]
        cost,i=min((fixed(mask|1<<i)[0],i) for i in range(N) if not mask>>i&1)
        return mass[mask]+cost,[i]+fixed(mask|1<<i)[1]
    v,path=fixed(0)
    def replay(j,path=None):
        C=root;mask=0
        for k in range(N+1):
            i=dp(C,mask)[2]
            if i<0:
                assert C>>j&1 and all(T[l]==T[j] for l in range(M) if C>>l&1)
                return k
            if path is not None:i=int(path[k])
            mask|=1<<i
            C&=sub[i] if j>>i&1 else ~sub[i]
    if idx<0:return [0]*8
    assert sum(replay(j) for j in range(M))==e<=v==sum(replay(j,path) for j in range(M))
    j=sum(int(x)<<i for i,x in enumerate(y))
    return [e/M,v/M,mx,replay(j),replay(j,path)]+[replay(j,o) for o in orders]
def tables(multi):
 for name,X,Y in itertools.chain(sources(),fresh()):
    seed=13001
    x,t,z,y=train_test_split(X,Y,stratify=Y,test_size=100,random_state=seed)
    sc=StandardScaler().fit(x)
    hs=[(32,16),(8,)]+([(4+2*i,) for i in range(18)] if multi else [])
    models=[MLPClassifier(hidden_layer_sizes=h,solver='lbfgs',max_iter=2000,random_state=seed+max(0,i-1)) for i,h in enumerate(hs)]
    if not multi:models.append(DecisionTreeClassifier(max_depth=2,random_state=seed))
    scores=np.array([m.fit(sc.transform(x),z).predict_proba(sc.transform(t))[:,1] for m in models])
    B,A=scores[:2]
    hidden=np.lexsort((-abs(rankdata(B)-rankdata(A)),((B>=.5)==(A>=.5)).astype(int)))[:N]
    Z=np.tile(y,(M,1));Z[:,hidden]=bits
    orders=[np.random.default_rng(seed).permutation(N),np.argsort(-abs(B-A)[hidden],kind='stable'),np.argsort(-abs(rankdata(B)-rankdata(A))[hidden],kind='stable')]
    yield name,scores,Z,y[hidden],orders
header='expected fixed_expected minimax adaptive fixed random score rank'.split()
if __name__=='__main__':
 with (out/'cells.csv').open('w') as file:
    w=csv.writer(file,lineterminator='\n')
    w.writerow(['name','rival','cap']+header)
    for name,scores,Z,y,orders in tables(False):
        for i in [1,2]:
            for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                w.writerow([name,i,r]+evaluate(T,y,orders))
        file.flush()
