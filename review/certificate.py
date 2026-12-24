"""Independently reconstruct a rate exclusion. Trees contain no individual rows."""
import audit,json
import numpy as np
from pathlib import Path
y,D=audit.rsna(raw=True)
N=len(y)
coeff=50*np.array(D,dtype=np.int64)
sign=2*np.array(y,dtype=np.int64)-1
def envelope(c,l,h,r):
    t=(l+h)//2
    p=(N-t)//2
    base=lambda s:s*p-p*(N-p)+int((c[c<=t]-s).sum())
    u,v=base(l),base(h)
    x,z=[np.maximum(0,sign*(c-s)) for s in (l,h)]
    order=np.argsort(-np.minimum(x,z),kind='stable')
    if r:
        # prefix with the fewest members for which the two tail sums are small
        tx=np.cumsum(x[order][::-1])[::-1]
        tz=np.cumsum(z[order][::-1])[::-1]
        m=max(r,int(np.count_nonzero((tx+u>=0)|(tz+v>=0))))
        lam=int(min(x[order[m-1]],z[order[m-1]]))
        if u+x[order[m:]].sum()>=0 or v+z[order[m:]].sum()>=0:lam=0
        x[order[:r]]=lam
        z[order[:r]]=lam
        u-=r*lam
        v-=r*lam
    return ((u,x),(v,z))

def check(a,b,k,w):
    for v,x in a:
        for u,z in b:
            combined=w*x+(10000-w)*z
            chosen=np.argpartition(combined,-k)[-k:]
            i=v+int(x[chosen].sum())
            j=u+int(z[chosen].sum())
            if w*i+(10000-w)*j>=0:return 1 if i<j else -1
    return 0

def tree(rect,r,k):
    (l,h),(u,v)=rect
    A=envelope(coeff[0],l,h,r)
    B=envelope(coeff[1],u,v,r)
    lo,hi=0,10000
    while lo<=hi:
        w=(lo+hi)//2
        result=check(A,B,k,w)
        if not result:
            # Sort the whole vector instead of relying on the partial selection.
            for x,X in A:
                for z,Z in B:
                    assert w*x+(10000-w)*z+int(np.sort(w*X+(10000-w)*Z)[-k:].sum())<0
            return w
        if result>0:lo=w+1
        else:hi=w-1
    assert l<h or u<v,rect
    i=int(h-l<v-u)
    a,b=rect[i]
    m=(a+b)//2
    return [tree([s if j==i else rect[j] for j in range(2)],r,k) for s in [(a,m),(m+1,b)]]

def leaves(T):
    return 1 if isinstance(T,int) else sum(map(leaves,T))
trace=json.loads(Path('results/E073/summary.json').read_text())['trace']
blocks=[(0,8000),(8001,12453)]+[(l,h) for l,h,_,_ in trace]
start=0
cert=[]
for l,h in blocks:
    assert l==start
    start=h+1
    r=l*167//10000
    T=tree([(1-N,N-1)]*2,r,h)
    cert.append(dict(low=l,high=h,r=r,tree=T))
    print(l,h,r,leaves(T),flush=True)
assert start*167//10000>=286
assert min(audit.margin(d,y,286,1,100) for d in D)<=0
out=Path('results/E075')
out.mkdir()
(out/'certificate.json').write_text(json.dumps(cert,separators=(',',':'))+'\n')
print('total leaves',sum(leaves(x['tree']) for x in cert))
