"""Portable frontier bounds for integer scores, no stored training data required."""
from itertools import combinations
import numpy as np
from data import sandwich,verdict,contrasts

def parse(a):
    if type(a)!=dict or set(a)!={'pairs','labels'}:raise ValueError('archive')
    y,P=a['labels'],a['pairs']
    if type(y)!=list or not 2<=len(y)<=1024 or any(type(x)!=int or x not in (0,1) for x in y):
        raise ValueError('binary labels')
    if type(P)!=list or not 1<=len(P)<=20:raise ValueError('pair count')
    for pair in P:
        if type(pair)!=list or len(pair)!=2:raise ValueError('pair')
        for r in pair:
            if type(r)!=list or len(r)!=len(y) or any(type(x)!=int or abs(x)>2**53-1 for x in r):
                raise ValueError('integer ranks')
    return np.array(y),np.array(P)

def archive(s,y,m):
    from scipy.stats import rankdata
    r=(2*rankdata(s,axis=1)).astype(int)
    return dict(labels=y.tolist(),pairs=[[r[i].tolist(),r[(i+1)%20].tolist()] for i in range(0,20,20//m)])

def table(d,y):
    n=len(y)
    g,_,margin=sandwich(d,y,0)
    sign=verdict(d,y)
    # For r hidden rows, the largest admissible one-direction flip count
    # is a running maximum over feasible counts through r.
    H=np.repeat(margin[:,None],n+1,axis=1)
    for j in np.flatnonzero(sign>0):
        bound=np.zeros(n+1,dtype=np.int64)
        for t in (0,1):
            costs=np.sort(g[j,(y==t)&(g[j]>0)]).cumsum()
            k=np.arange(1,len(costs)+1)
            ok=k[costs<=margin[j]+k*k]
            bound[ok]=ok
        H[j]+=np.maximum.accumulate(bound)**2
    return g,H

def groups(m,degree):
    return [J for r in range(1,min(m,degree)+1) for J in combinations(range(m),r)]

def exclusions(g,H,degree,dynamic=True):
    m,n=g.shape
    scale=np.maximum(1,g.sum(1))
    sets=groups(m,degree)
    cuts=[]
    for start in range(0,len(sets),128):
        batch=sets[start:start+128]
        w=np.zeros((len(batch),m),np.int64)
        for i,J in enumerate(batch):
            a=scale[list(J)]
            w[i,list(J)]=np.maximum(1,np.rint(1e6*a.min()/a))
        cost=np.sort(w@g,axis=1).cumsum(1)
        limits=w@(H[:,1:] if dynamic else H[:,-1:])
        bad=cost>limits
        for i in np.flatnonzero(bad.any(1)):
            r=int(bad[i].argmax())+1
            J=batch[i]
            cuts.append([sum(1<<j for j in J),n-r])
    return cuts

def upper(m,n,cuts):
    first=np.zeros(1<<m,np.int32)
    sizes=np.zeros(1<<m,np.int8)
    for mask,end in cuts:first[mask]=max(first[mask],end+1)
    for j in range(m):
        z=first.reshape(-1,2,1<<j)
        np.maximum(z[:,1],z[:,0],out=z[:,1])
        sizes[1<<j:2<<j]=sizes[:1<<j]+1
    starts=np.full(m+1,n+1)
    np.minimum.at(starts,sizes,first)
    return (np.searchsorted(starts,np.arange(n+1),side='right')-1).tolist()

def witnesses(d,y,g,H,steps=0):
    n=len(y)
    scale=np.maximum(1,g.sum(1))
    order=np.argsort((scale-H[:,0])/scale,kind='stable')
    chosen=[]
    last=0
    for k in range(1,len(d)+1):
        J=order[:k]
        a=g[J]/scale[J,None]
        target=1-H[J,0]/scale[J]
        w=np.ones(k)
        best=n+1
        for it in range(steps+1):
            idx=np.argsort(-(w@a),kind='stable')
            def test(b):
                z=np.full(n,-1)
                z[idx[:b]]=y[idx[:b]]
                return np.count_nonzero(verdict(d,z))>=k
            if best>0 and (best>n or test(best-1)):
                l,r=-1,min(best-1,n)
                while l+1<r:
                    b=(l+r)//2
                    if test(b):r=b
                    else:l=b
                best=r
                rows=idx[:r].tolist()
            if best<=last or not best:break
            residual=target-a[:,idx[:best-1]].sum(1)
            w*=np.exp(5*residual)
            w/=w.max()
        chosen.append(rows)
        last=best
    return chosen

def lower(n,chosen):
    lo=np.zeros(n+1,dtype=int)
    for k,S in enumerate(chosen,1):lo[len(S):]=k
    return lo.tolist()

def solve(a,degree=3,steps=3):
    y,P=parse(a)
    m,_,n=P.shape
    d=contrasts(P.reshape(-1,n),[(2*i,2*i+1) for i in range(m)])
    g,H=table(d,y)
    rows=witnesses(d,y,g,H,steps)
    cuts=exclusions(g,H,degree)
    return dict(version=3,degree=degree,rows=rows,cuts=cuts,lo=lower(n,rows),hi=upper(m,n,cuts))
