# RUN 560 Exhaustive comparison of adaptive and fixed multi-change review, balanced rank embedding.
from itertools import combinations
from functools import lru_cache
import numpy as np
def masks(n,k):
 return [sum(1<<i for i in a) for a in combinations(range(n),k)]
def game(n,k,e,E,A,c):
 allrows=(1<<n)-1
 def bits(x):return [1<<j for j in range(n) if x>>j&1]
 price=[sum(c[i] for i in range(n) if x>>i&1) for x in range(1<<n)]
 @lru_cache(None)
 def dp(S,F):
    if A&S==A and not any(F==D&S and (D&~S).bit_count()<=e for D in E):return price[S]
    return min(max(dp(S|j,F),dp(S|j,F|j) if F.bit_count()<k else 0) for j in bits(allrows^S))
 fixed=min(price[s] for s in range(1<<n) if s&A==A and all((D&s).bit_count()>k or (D&~s).bit_count()>e for D in E))
 groups={}
 for D in E:
    if (D&A).bit_count()==k:groups.setdefault(D&A,[]).append(D&~A)
 if e==1:
    S=A
    while True:
        old=S
        for D in E:
            if (D&S).bit_count()==k:S|=D
        if old==S:break
    assert price[S]==fixed
 def hit(g):
    if e==1:
        u=0
        for d in g:u|=d
        return price[u]
    return min(price[s] for s in range(1<<n) if all(s&d for d in g))
 v=price[A]+max(map(hit,groups.values()),default=0)
 assert dp(0,0)==v<=fixed
 return v<fixed
def embed(q,m):
 # Zero-based increasing ranks. Move q selected negatives up by m.
 p=100*m;n=2*p;B=100*m*m-q*m+1
 y=np.r_[np.zeros(p,int),np.ones(p,int)]
 r=np.arange(n);s=r.copy()
 for j in range(q):s[j],s[j+m]=s[j+m],s[j]
 # Shift positives left in the original ranking, leaving final ranks sorted
 a,b=divmod(B,10*m)
 r[p:p+a]-=10*m
 if b:r[p+a]-=b
 r[p-10*m:p]=np.setdiff1d(np.arange(p-10*m,p+a+bool(b)),r[p:p+a+bool(b)])
 assert np.array_equal(np.sort(r),np.arange(n)) and np.array_equal(np.sort(s),np.arange(n))
 assert (s-r)@y==B
 def auc(rank,z):
    order=z[rank.argsort()]
    return (order*np.cumsum(1-order)).sum()
 for j in range(q+1):
    z=y.copy();z[:j]=1
    assert 100*(auc(s,z)-auc(r,z))>z.sum()*(n-z.sum()) if j==q else 100*(auc(s,z)-auc(r,z))<=z.sum()*(n-z.sum())
 assert ((s-r)*(1-2*y))[q:].max()<=0
 return q+1
if __name__=='__main__':
 rng=np.random.default_rng(560);cases=gap=0
 for n in range(2,5):
    for k in range(1,n):
        for e in range(1,n-k+1):
            sets=masks(n,k+e)
            for j in range(1<<len(sets)):
                E=[d for i,d in enumerate(sets) if j>>i&1]
                for A in range(1,1<<n):
                    for c in [[1]*n,list(range(1,n+1))]:
                        gap+=game(n,k,e,E,A,c);cases+=1
 print('exhaustive',cases,gap)
 for k in [1,2,3,5]:
    for e in [1,2,3,5]:
        n=k+e+1
        for _ in range(4):
            E=[d for d in masks(n,k+e) if rng.random()<.6]
            gap+=game(n,k,e,E,int(rng.integers(1,1<<n)),rng.integers(1,6,n).tolist());cases+=1
 print('PASS',cases,'strict',gap,'direct rank tests',sum(embed(q,m) for q in range(2,11) for m in (q*q,q*q+1)))
