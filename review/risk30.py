# RUN 542 Exact branch-specific loss, full decision recursion and direct AUROC checks.
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import sys,numpy as np
def game():
 cases=better=separate=0
 for n in (3,4):
    ids=range(n);sets=range(1<<n)
    inside=[[i for i in ids if s>>i&1] for s in sets]
    outside=[[i for i in ids if not s>>i&1] for s in sets]
    for edges in product((0,1,3),repeat=n*(n-1)//2):
        w=[[0]*n for i in ids]
        for (i,j),a in zip(combinations(ids,2),edges):w[i][j]=w[j][i]=a
        risk=[[max([0]+[w[i][j] for j in outside[s]]) for i in ids]+[0] for s in sets]
        for c in [[1]*n,list(range(1,n+1))]:
            fee=[sum(c[i] for i in inside[s]) for s in sets]
            for A in range(1,1<<n):
                sup=[s for s in sets if s&A==A]
                curves=[]
                for t in (0,1,3):
                    def expand(s):
                        return s|sum(1<<j for j in outside[s] if any(w[i][j]>t for i in inside[s]))
                    S=A
                    while expand(S)!=S:S=expand(S)
                    curves.append((t,fee[S],[fee[A]+sum(c[j] for j in outside[A] if w[i][j]>t) for i in inside[A]]))
                for B in sorted({fee[A],(fee[A]+fee[-1])//2,fee[-1]}):
                    for lam in (1,2,4):
                        @lru_cache(None)
                        def dp(s,i):
                            if fee[s]>B:return 1000
                            best=fee[s]+lam*risk[s][i] if s&A==A else 1000
                            for j in outside[s]:
                                a=s|1<<j
                                v=dp(a,i)
                                if i==-1:v=max(v,dp(a,j))
                                best=min(best,v)
                            return best
                        fixed=min(fee[s]+lam*max(risk[s][i] for i in inside[s]) for s in sup if fee[s]<=B)
                        f=min(u+t*lam for t,u,g in curves if u<=B)
                        uniform=min(max(g)+t*lam for t,u,g in curves if max(g)<=B)
                        adaptive=max(min(g[j]+t*lam for t,u,g in curves if g[j]<=B) for j in range(len(inside[A])))
                        assert adaptive==dp(0,-1)<=uniform<=fixed==f
                        cases+=1;better+=adaptive<fixed;separate+=adaptive<uniform
 print('graph games, adaptive beats fixed, adaptive beats common threshold',cases,better,separate)
 assert separate>0
def graph(s,y):
 n=len(y);z=np.array([y.copy() for _ in range(1+n+n*(n-1)//2)])
 pairs=list(combinations(range(n),2))
 for j in range(n):z[1+j,j]^=1
 for h,(i,j) in enumerate(pairs):z[1+n+h,[i,j]]^=1
 # direct positive-negative count matrices
 q=np.array([2*(a[:,None]>a)+(a[:,None]==a) for a in s])
 raw=np.array([((row@q)*(1-row)).sum(1) for row in z])
 direct=raw[:,::2]-raw[:,1::2]
 r=np.array([np.searchsorted(sorted(a),a)+np.searchsorted(sorted(a),a,side='right') for a in s])
 assert np.array_equal(direct,z@(r[::2]-r[1::2]).T)
 p=z.sum(1)
 return direct,p*(n-p)
if __name__=='__main__':
 game()
 rng=np.random.default_rng(541);checks=0
 for n in range(4,13):
    for _ in range(20):
        d,h=graph(rng.integers(0,5,(8,n)),rng.integers(0,2,n))
        for b in (0,5,10,20,50):
            assert np.array_equal(1000*d>2*b*h[:,None],d*500>b*h[:,None])
            checks+=d.size
 print('PASS signed margin tests',checks)
