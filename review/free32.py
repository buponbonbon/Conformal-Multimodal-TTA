# RUN 565 Test unrestricted reversal families, feasibility, arbitrary-order minimax and fixed closure.
from functools import lru_cache
from itertools import combinations
import random
def formula(n,k,A,E,c):
 def cost(s):return sum(w for i,w in enumerate(c) if s>>i&1)
 S=A
 while True:
    old=S
    for D in E:
        if D.bit_count()<=k+1 and (D&~S).bit_count()<=1:S|=D
    if S==old:break
 bad=lambda s:any(D.bit_count()<=k and (D&~s).bit_count()<=1 for D in E)
 F=float('inf') if bad(S) else cost(S)
 branch={}
 for D in E:
    C=D&A
    if C.bit_count()==k and (D&~A).bit_count()==1:
        branch[C]=branch.get(C,A)|D
 V=float('inf') if bad(A) else max([cost(A)]+list(map(cost,branch.values())))
 return F,V
def oracle(n,k,A,E,c):
 INF=float('inf')
 def cost(s):return sum(c[i] for i in range(n) if 1<<i&s)
 def safe(s,f):return s&A==A and not any(d&s==f and (d&~s).bit_count()<=1 for d in E)
 @lru_cache(None)
 def dp(s,f):
    if safe(s,f):return cost(s)
    return min((max(dp(s|j,f),dp(s|j,f|j) if f.bit_count()<k else 0) for j in [1<<i for i in range(n)] if not s&j),default=INF)
 fixed=min((cost(s) for s in range(1<<n) if s&A==A and not any((d&s).bit_count()<=k and (d&~s).bit_count()<=1 for d in E)),default=INF)
 return fixed,dp(0,0)
if __name__=='__main__':
 R=random.Random(565);cnt=imp=save=rescue=0
 for n in range(2,8):
    for rep in range(2**(2**n-1) if n<=3 else 100):
        E=[i for i in range(1,2**n) if (rep>>(i-1)&1 if n<=3 else R.random()<.08)]
        for A in (range(1,2**n) if n<=3 else [R.randrange(1,2**n)]):
            for k in range(1,min(n,5)+1):
                c=[R.randint(1,7) for _ in range(n)]
                f,v=formula(n,k,A,E,c)
                assert (f,v)==oracle(n,k,A,E,c)
                cnt+=1;imp+=v==float('inf');save+=v<f;rescue+=v<f==float('inf')
 print('PASS unrestricted',cnt,'adaptive infeasible',imp,'strict',save,'adaptive only',rescue)
