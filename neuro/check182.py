from deadline_search import *
from functools import cache
rng=np.random.default_rng(18201)
def direct(B,A,s,q,r):
    ids=np.flatnonzero(s<0);k=len(ids)
    X=(np.arange(1<<k)[:,None]>>np.arange(k))&1
    Z=np.tile(s,(len(X),1));Z[:,ids]=X
    if r:Z=np.concatenate([Z[None],Z[None]^np.eye(len(s),dtype=int)[:,None,:]]).reshape(-1,len(s))
    p=Z.sum(1)
    def pairs(v):return ((Z@(2*(v[:,None]>v)+(v[:,None]==v)))*(1-Z)).sum(1)
    ok=50*(pairs(B)-pairs(A))>p*(len(s)-p)
    b,a=B>=.5,A>=.5
    for u in (1,4):
        U=u*p+(5-u)*b.sum();V=u*p+(5-u)*a.sum()
        ok&=500*((Z@b)*V-(Z@a)*U)>U*V
    good=ok.reshape(-1,len(X)).all(0)
    D=2 if q is None else 4
    Q=np.ones(k,dtype=int) if q is None else q[ids]
    @cache
    def best(mask,pattern,h):
        if not any(good[(np.arange(len(X))&mask)==pattern]):return D**h
        if not h:return 0
        return max((D-Q[i])*best(mask|1<<i,pattern,h-1)+Q[i]*best(mask|1<<i,pattern|1<<i,h-1) for i in range(k) if not mask>>i&1)
    return [best(0,0,h) for h in range(2,6)]
with open('results/E182/stress.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('trial positives cap denominator budget value expected'.split())
 for trial in range(240):
    n=16
    B,A=rng.integers(0,5,(2,n))/4
    B[0]=A[1]=1
    s=np.full(n,-1,dtype='i');s[6:]=0
    s[6:6+[1,5,9][trial%3]]=1
    for q in [None,rng.integers(1,4,n)]:
        for r in [0,1]:
            for h,t in enumerate(direct(B,A,s,q,r),2):
                v,_=run(B,A,s,h,r,q)
                w.writerow([trial,sum(s==1),r,2 if q is None else 4,h,v,t])
                assert v==t
