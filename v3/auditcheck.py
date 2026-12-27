"""Independent audit of portable sufficient evidence. No solver calls."""
import numpy as np
from scipy.stats import rankdata
import json
from engine import parse

def require(flag):
    if not flag:raise ValueError('invalid evidence')

def verify(a,p):
    y,P=parse(a)
    m,_,n=P.shape
    require(type(p)==dict and set(p)=={'version','degree','rows','cuts','lo','hi'})
    require(type(p['version'])==int and p['version']==3 and type(p['degree'])==int and 1<=p['degree']<=m)
    require(type(p['rows'])==list and len(p['rows'])==m)
    D=(2*rankdata(P,axis=-1)).astype(np.int64)
    D=D[:,0]-D[:,1]
    lo=[0]*(n+1)
    for i,S in enumerate(p['rows'],1):
        require(type(S)==list and len(S)<=n and all(type(j)==int and 0<=j<n for j in S) and len(set(S))==len(S))
        fixed=(D[:,S]@y[S])[:,None]
        free=np.sort(np.delete(D,S,axis=1),axis=1)
        t=int(sum(y[S]))+np.arange(n-len(S)+1)
        def margin(z):
            return 50*(fixed+np.c_[np.zeros(m,dtype=int),z.cumsum(1)])-t*(n-t)
        certified=(margin(free).min(1)>0)|(margin(free[:,::-1]).max(1)<=0)
        require(int(certified.sum())>=i)
        lo[len(S):]=[i]*(n+1-len(S))
    pos=int(y.sum())
    scores=50*(D@y)-pos*(n-pos)
    gain=np.maximum(0,(n-2*pos-50*D)*(1-2*y)*np.where(scores>0,1,-1)[:,None])
    limits=np.zeros((m,n+1),dtype=np.int64)
    for i,row in enumerate(gain):
        h=int(abs(scores[i]))-int(scores[i]>0)
        valid={0}
        if scores[i]>0:
            for t in (0,1):
                total=0
                for k,v in enumerate(sorted(int(x) for x in row[(y==t)&(row>0)]),1):
                    total+=v
                    if total-k*k<=h:valid.add(k)
        j=0
        for r in range(n+1):
            if r in valid:j=r
            limits[i,r]=h+j*j
    scale=np.maximum(gain.sum(1),1)
    dead=np.full(1<<m,-1,dtype=np.int32)
    require(type(p['cuts'])==list and len(p['cuts'])<=4096)
    lastmask=0
    for entry in p['cuts']:
        require(type(entry)==list and len(entry)==2)
        mask,b=entry
        require(type(mask)==int and 0<mask<1<<m and mask.bit_count()<=p['degree'])
        require(type(b)==int and 0<=b<n and dead[mask]==-1)
        J=[j for j in range(m) if mask>>j&1]
        weights=np.array([max(1,round(1000000*int(min(scale[J]))/int(scale[j]))) for j in J])
        price=weights@gain[J]
        require(int(np.partition(price,n-b-1)[:n-b].sum())>int(weights@limits[J,n-b]))
        dead[mask]=b
    pop=np.zeros(1<<m,dtype=np.int8)
    for j in range(m):
        step=1<<j
        pop[step:2*step]=pop[:step]+1
        block=dead.reshape(-1,2*step)
        block[:,step:]=np.maximum(block[:,:step],block[:,step:])
    expire=[int(dead[pop==j].min()) for j in range(m+1)]
    hi=[max(i for i,e in enumerate(expire) if e<b) for b in range(n+1)]
    for key,expected in [('lo',lo),('hi',hi)]:
        require(type(p[key])==list and all(type(t)==int for t in p[key]) and p[key]==expected)
    require(all(l<=h for l,h in zip(lo,hi)))
    return True
