# RUN 528 Exact mandatory-set protection under one authoritative change, plus strict rank star.
import itertools,functools,numpy as np
games=gap=0
for n in [4,5]:
    edges=list(itertools.combinations(range(n),2))
    for graph in range(1<<len(edges)):
        N=[0]*n
        for j,(a,b) in enumerate(edges):
            if graph>>j&1:N[a]|=1<<b;N[b]|=1<<a
        for prices in [list(range(1,n+1)),[1]*n]:
            cost=[sum(c for i,c in enumerate(prices) if m>>i&1) for m in range(1<<n)]
            for A in range(1,1<<n):
                @functools.cache
                def dp(m,changed):
                    unseen=[i for i in range(n) if not m>>i&1]
                    if m&A==A and (changed<0 or all(not graph>>j&1 or changed not in (a,b) or (m>>a&1 and m>>b&1) for j,(a,b) in enumerate(edges))):return 0
                    return min(prices[i]+max(dp(m|1<<i,changed),dp(m|1<<i,i) if changed<0 else 0) for i in unseen)
                exact=dp(0,-1)
                bound=max(cost[A|N[i]] for i in range(n) if A>>i&1)
                assert exact==bound
                batch=min(cost[m] for m in range(1<<n) if m&A==A and not any(graph>>j&1 and (m>>a^m>>b)&1 for j,(a,b) in enumerate(edges)))
                assert exact<=batch
                games+=1;gap+=batch>exact
                dp.cache_clear()
    print(n,games,gap,flush=True)
tests=0
for n in [3,4,8,16,32,64]:
    y=np.zeros(n,int);y[0]=1
    scores=[]
    for i in range(1,n):
        b=np.arange(n);b[0],b[-1]=b[-1],b[0]
        b[i],b[-1]=b[-1],b[i]
        # Put the center last and the leaf first in the second ranking.
        a=b.copy();a[0],a[i]=a[i],a[0]
        assert b[0]==n-1 and b[i]==0
        scores.append([a,b])
    X=np.array(scores)
    for k in [0,1,2]:
        for f in itertools.combinations(range(n),k):
            z=y.copy();z[list(f)]^=1
            v=np.sign(X[:,:,z==1][:,:,:,None]-X[:,:,z==0][:,:,None,:]).sum((2,3))
            h=50*(v[:,0]-v[:,1])>z.sum()*(n-z.sum())
            assert np.array_equal(h,[f==(0,i) for i in range(1,n)])
            tests+=n-1
print('PASS',games,'games',gap,'strict',tests,'star checks')
