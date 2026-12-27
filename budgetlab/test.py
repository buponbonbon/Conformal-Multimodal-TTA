from prelabel import *
import sys,csv
n=8
Y=(np.arange(256)[:,None]>>np.arange(8))&1
P=Y.sum(1)
G=np.array(list(product((-1,0,1),repeat=n)))
allowed=np.all((G[:,None]<0)|(G[:,None]==Y),axis=2).astype('i')
def pairs(s):return ((Y@(2*(s[:,None]>s)+(s[:,None]==s)))*(1-Y)).sum(1)
rng=np.random.default_rng(20301)
with open('results/E'+sys.argv[1]+'/exact.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['trial','m','single','shared','proposed','exact'])
 for i in range(100):
    m=i%3+2
    S=rng.integers(0,5,(m+1,n)) if i else np.zeros((m+1,n))
    # pairs() counts twice the wins
    T=np.column_stack([50*(pairs(s)-pairs(S[0]))>P*(n-P) for s in S[1:]])
    hits=allowed@T.astype('i')
    valid=np.all((hits==0)|(hits==allowed.sum(1)[:,None]),axis=1)
    exact=np.sum(G[valid]>=0,axis=1).min()
    bounds,proof=solve(contrasts(S,[(j,0) for j in range(1,m+1)]))
    assert bounds[-1]<=exact,(i,bounds,exact)
    w.writerow([i,m,*bounds,exact])
