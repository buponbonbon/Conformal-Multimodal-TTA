# RUN 531 Balanced strict ranks, zero single-class completions, every double flip.
import numpy as np
total=0
for h in (100,200,300,400,500,1000):
    n=2*h;r=h//100-1
    # rows in ascending order of second model: leaf, interior positives, negatives, center
    y=np.array([0]+[1]*(h-1)+[0]*(h-1)+[1])
    a=np.arange(n);a[0],a[-1]=a[-1],a[0]
    a[1:h]+=r;a[h:h+r]-=h-1
    assert sorted(a)==list(range(n))
    b=np.arange(n)
    d=2*(a-b)
    u=int(d@y); deficit=h*h//50-u
    assert deficit==6*h+h//50-4
    tests=0
    for i in range(-1,n):
        z=y.copy()
        if i>=0:z[i]^=1
        t=1-2*z
        p=z.sum()
        assert 50*d@z<=p*(n-p)
        tests+=1
        if i<0:continue
        verdict=50*(d@z+d*t)>(p+t)*(n-p-t)
        assert np.array_equal(np.flatnonzero(verdict[i+1:])+i+1,[n-1] if i==0 else [])
        tests+=n-1-i
    for ix in [[],[0],[n-1],[0,n-1],[1,h],[0,h],[n-1,1]]:
        z=y.copy();z[ix]^=1
        p=int(z.sum())
        direct=sum((a[z==1,None]>a[None,z==0]).sum(1))-sum((b[z==1,None]>b[None,z==0]).sum(1))
        assert 100*direct==50*d@z
        assert (100*direct>p*(n-p))==(ix==[0,n-1])
    total+=tests
    print(h,r,deficit,tests)
print('PASS',total,'balanced masks and 42 direct checks')
