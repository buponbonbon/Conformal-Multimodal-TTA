"""Exact common review plans. Binary decisions thresholded at 0.5 by default."""
from pathlib import Path
from functools import lru_cache
import runpy
root=Path(__file__).resolve().parents[1]
auc=runpy.run_path(str(root/'review/audit.py'))
fb=runpy.run_path(str(root/'metric/verify.py'))
def groups(B,A,y,threshold=.5):
    d=[x-z for x,z in zip(auc['ranks'](B),auc['ranks'](A))]
    g={}
    for i,v in enumerate(y):
        g.setdefault((int(B[i]>=threshold),int(A[i]>=threshold),v),[]).append(i)
    if not all(any(k[j] for k in g) for j in (0,1)):raise ValueError('Zero predicted positives')
    keys=sorted(g)
    return d,keys,[sorted(g[k],key=lambda i:-(2*k[2]-1)*d[i]) for k in keys]

def plan(B,A,y,r,limit=10000,mode='joint'):
    d,K,G=groups(B,A,y)
    n=len(y);hi=tuple(map(len,G));zero=(0,)*len(G)
    def cases(t):return [i for L,m in zip(G,t) for i in L[:m]]
    def replace(t,j,v):return t[:j]+(v,)+t[j+1:]
    @lru_cache(None)
    def test(t):
        if test.cache_info().misses>limit:raise TimeoutError
        if mode!='F':
            s=[-1]*n
            for i in cases(t):s[i]=y[i]
            if auc['margin'](d,s,r,1,100)<=0:return False
        if mode!='AUROC':
            C={}
            for (i,j,v),a,b in zip(K,t,hi):
                C[i,j,v]=a
                C[i,j,-1]=C.get((i,j,-1),0)+b-a
            paths=set(fb['candidates'](C,r))
            if any(fb['slack'](paths,u,v)<=0 for u,v in ((1,4),(4,1))):return False
        return True
    if not test(hi):return dict(status='impossible',size=None,calls=1)
    best=hi
    def minimize(u,l,j):
        left,right=l[j],u[j]
        while left<right:
            v=(left+right)//2
            if test(replace(u,j,v)):right=v
            else:left=v+1
        return left
    lower=0
    def visit(l,u,depth=0):
        nonlocal best,lower
        if sum(l)>=sum(best) or not test(u):return
        if sum(u)<sum(best):best=u
        # Independent necessary minima with all other coordinates maximized.
        l=tuple(minimize(u,l,j) for j in range(len(u)))
        if depth==0:lower=sum(l)
        if sum(l)>=sum(best):return
        if test(l):best=l;return
        if depth==0:
            for indices in (range(len(u)),reversed(range(len(u)))):
                t=u
                for j in indices:
                    t=replace(t,j,minimize(t,l,j))
                    if sum(t)<sum(best):best=t
        if sum(l)>=sum(best):return
        u=tuple(min(b,a+sum(best)-1-sum(l)) for a,b in zip(l,u))
        if not test(u):return
        j=max(range(len(u)),key=lambda j:u[j]-l[j])
        if u[j]==l[j]:return
        m=(u[j]+l[j])//2
        visit(l,replace(u,j,m),depth+1)
        visit(replace(l,j,m+1),u,depth+1)
    try:visit(zero,hi);status='optimal';lower=sum(best)
    except TimeoutError:status='bounded'
    return dict(status=status,size=sum(best),lower=lower,cases=sorted(cases(best)),calls=test.cache_info().currsize)
