import ctypes as ct, numpy as np, itertools, json,sys
from scipy.stats import rankdata
from pathlib import Path
lib=ct.CDLL('/tmp/stop.so').audit
def audit(B,A):
    n=len(B)
    assert n<=512 and min(max(B),max(A))>=.5
    d=np.array(2*(rankdata(B)-rankdata(A)),dtype='i')
    c=np.array(2*(B>=.5)+(A>=.5),dtype='i')
    def call(s,r):
        assert r in (0,1) and len(s)==n and s.dtype==np.int32 and s.flags.c_contiguous
        return lib(n,r,*[ct.c_void_p(x.ctypes.data) for x in (d,c,s)])
    return call
def brute(B,A,Z,r):
    p=Z.sum(1)
    def pairs(x):
        m=2*(x[:,None]>x)+(x[:,None]==x)
        return ((Z@m)*(1-Z)).sum(1)
    a=50*(pairs(B)-pairs(A))>p*(len(B)-p)
    def score(x,b):
        t=x>=.5
        return (1+b)*(Z@t)/(b*p+t.sum())
    f=np.logical_and.reduce([score(B,b)-score(A,b)>.01000000001 for b in (.25,4)])
    near=(Z[:,None]!=Z).sum(2)<=r
    return (~near|a).all(1),(~near|f).all(1)
if __name__=='__main__':
    rng=np.random.default_rng(12201)
    Z=np.array(list(itertools.product([0,1],repeat=7)))
    S=np.array(list(itertools.product([-1,0,1],repeat=7)),dtype='i')
    comp=((S[:,None]<0)|(S[:,None]==Z)).all(2)
    out=dict(count=0,gaps=0)
    for _ in range(60):
        B,A=rng.integers(0,5,(2,7))/4
        B[0]=A[1]=1
        call=audit(B,A)
        for r in [0,1]:
            a,f=brute(B,A,Z,r)
            target=sum((1<<j)*(comp&t).any(1) for j,t in enumerate([a,f,a&f]))+8*(~comp|(a&f)).all(1)
            got=np.array([call(s,r) for s in S])
            assert np.array_equal(got,target), (B,A,r,S[got!=target][0],got[got!=target][0],target[got!=target][0])
            out['count']+=len(S)
            out['gaps']+=int(sum(got==3))
            if 3 in got and 'example' not in out:out['example']=[B.tolist(),A.tolist(),r,S[got==3][0].tolist()]
    print(out)
    Path('results/E'+sys.argv[1]+'/oracle.json').write_text(json.dumps(out)+'\n')
