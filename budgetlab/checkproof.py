"""Independent checker. No solver or search dependencies."""
import numpy as np,json,sys,csv
from scipy.stats import rankdata
from pathlib import Path
if not __debug__:raise RuntimeError
def check(S,y,m,method,obj):
    assert m in (10,20) and len(y)==1024 and set(y)<= {0,1}
    n=len(y);b=716
    r=np.array(2*rankdata(S,axis=1),dtype=np.int64)
    D=(r-np.roll(r,-1,axis=0))[::20//m]
    p=int(sum(y))
    score=50*(D@y)-p*(n-p)
    subset=obj['rows']
    assert len(set(subset))==len(subset)==b and all(type(i)==int and 0<=i<n for i in subset)
    unknown=np.delete(D,subset,axis=1)
    P=sum(y[subset])+np.arange(n-b+1)
    fixed=D[:,subset]@y[subset]
    a=np.sort(unknown,axis=1)
    def margin(mat):
        return 50*(fixed[:,None]+np.c_[np.zeros(m,dtype=int),mat.cumsum(1)])-P*(n-P)
    cert=(margin(a).min(1)>0)|(margin(a[:,::-1]).max(1)<=0)
    assert cert.sum()==obj['lo']
    gain=np.zeros_like(D);allow=[]
    for j,row in enumerate(D):
        sign=1 if score[j]>0 else -1
        h=int(abs(score[j]))-int(sign>0)
        g=np.maximum(0,sign*(n-2*p-50*row)*(1-2*y))
        gain[j]=g
        if sign>0:
            bound=0
            for t in (0,1):
                total=0
                for i,c in enumerate(sorted(map(int,g[(y==t)&(g>0)]))[:n-b],1):
                    total+=c
                    if total-i*i<=h:bound=max(bound,i)
            h+=(n-b if method=='loose' else bound)**2
        allow.append(h)
    blocked=np.zeros(1<<m,dtype=bool)
    for J,w in obj['proof']:
        assert len(set(J))==len(J)==len(w) and all(type(i)==int and 0<=i<m for i in J)
        assert all(type(v)==int and 0<=v<=10**6 for v in w)
        price=np.array(w)@gain[J]
        assert sum(map(int,np.partition(price,n-b)[:n-b]))>sum(v*allow[i] for i,v in zip(J,w))
        blocked[sum(1<<i for i in J)]=True
    for i in range(m):
        z=blocked.reshape(-1,2,1<<i)
        z[:,1]|=z[:,0]
    size=np.zeros(1<<m,dtype=np.uint8)
    for i in range(m):size[1<<i:2<<i]=size[:1<<i]+1
    assert obj['lo']<=max(size[~blocked])<=obj['hi']<=m
if __name__=='__main__':
    root=Path('results/E'+sys.argv[1])
    for k,m,method,l,h,*_ in list(csv.reader((root/'run.csv').open()))[1:]:
        obj=json.loads((root/f'{k}_{m}_{method}.json').read_text())
        assert (obj['lo'],obj['hi'])==(int(l),int(h))
        data=np.load('/tmp/trajectories194/'+k+'.npz')
        sl=slice(-1024,None) if sys.argv[1]=='237' else slice(1024)
        check(data['S'][-1,:,sl],data['z'][sl],int(m),method,obj)
        print(k,m,method,l,h,flush=True)
