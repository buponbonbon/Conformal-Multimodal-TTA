import numpy as np,csv,sys
from pathlib import Path
from prelabel import contrasts,product
def verdict(d,z):
    p=(z==1).sum()
    a=np.sort(d[:,z<0],axis=1)
    t=p+np.arange(a.shape[1]+1)
    base=50*(d@(z==1))[:,None]-t*(len(z)-t)
    def val(r):return base+50*np.pad(r.cumsum(1),((0,0),(1,0)))
    return (val(a).min(1)>0).astype(int)-(val(a[:,::-1]).max(1)<=0)
def choose(d,z,prior,b,method):
    u=np.flatnonzero(z<0)
    live=verdict(d,z)==0
    if not live.any():return u
    D=d[live]
    A=D[:,u]
    if method=='sum':return u[np.argsort(-abs(A).sum(0))]
    if method=='max':return u[np.argsort(-abs(A).max(0))]
    if method=='random':return np.random.default_rng(21801+len(u)).permutation(u)
    q=np.where(z<0,prior,z)
    margin=D@q-q.sum()*(len(z)-q.sum())/50
    adverse=A*np.where(margin[:,None]>0,1,-1)
    loss=np.maximum(adverse,0)*q[u]+np.maximum(-adverse,0)*(1-q[u])
    R=loss/np.maximum(abs(margin[:,None]),1)
    if method=='expected':return u[np.argsort(-loss.sum(0))]
    need=R.sum(1)-1
    count=(np.sort(R)[:,::-1].cumsum(1)<need[:,None]).sum(1)+1
    if method=='fast':return u[np.argsort(-R[count.argmin()])]
    masks=np.array(list(product((0,1),repeat=len(R))))[1:]
    w=masks.astype(float)
    best=(-1,-1,-np.inf)
    for it in range(12):
        score=w@R
        idx=np.argsort(-score,axis=1)
        omitted=np.ones_like(score)
        np.put_along_axis(omitted,idx[:,:b],0,axis=1)
        risk=omitted@R.T
        for i,r in enumerate(risk):
            key=((r<1).sum(),(1/(1+r*r)).sum(),-r.min())
            if key>best:best=key;order=idx[i]
        w*=np.exp(np.minimum(risk,3))
        w/=w.max(1,keepdims=True)
    return u[order]
def run(d,y,q,b,method):
    z=np.full(len(y),-1)
    while b:
        idx=choose(d,z,q,b,method)[:min(b,32)]
        z[idx]=y[idx]; b-=len(idx)
    v=verdict(d,z)
    assert np.all((v==0)|(v==verdict(d,y)))
    return np.count_nonzero(v)
names='random sum max fast expected portfolio'.split()
def report(X):
    a=np.array(X).mean(1)
    j=a.mean(0)[:-1].argmax()
    g=a[:,-1]-a[:,j]
    print(names,a.mean(0),names[j],g.mean(),sum(g>0),np.percentile(np.random.default_rng(21801).choice(g,(10000,len(g))).mean(1),[2.5,97.5]))
if __name__=='__main__':
    X=[]
    with open('results/E'+sys.argv[1]+'/counts.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['source','budget']+names)
        for path in sorted(Path('/tmp').glob('truth_*.npy')):
            key=path.stem[6:]
            S=np.load('/tmp/nat_'+key+'.npy');y=np.load(path)
            d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
            rows=[]
            for b in [128,153,179,204,230]:
                rows.append([run(d,y,S.mean(0),b,m) for m in names])
                w.writerow([key,b,*rows[-1]])
            X.append(rows)
            print(key,np.mean(rows,0))
    assert len(X)==10
    report(X)
