# RUN 522b Validate simultaneous signed-margin oracle using direct pair counts.
from margin28 import *
from fractions import Fraction
import math
rng=np.random.default_rng(522)
tests=0
for trial in range(150):
    n=int(rng.integers(3,12))
    X=rng.integers(4,size=(8,n))
    y=rng.integers(2,size=n)
    u=rng.random(n)<.3
    def score(z):
        p=int(z.sum())
        mat=np.sign(X[:,z==1][:,:,None]-X[:,z==0][:,None,:]).sum((1,2))
        return [math.ceil(Fraction(K*int(k),max(1,2*p*(n-p)))) for k in mat[::2]-mat[1::2]]
    v,a,b=grid(contrast(X),y,u)
    for i in np.flatnonzero(~u):
        for t in (0,1):
            z=y.copy();z[i]^=t
            rows=[score(z)]
            for j in np.flatnonzero(~u):
                if i==j:continue
                w=z.copy();w[j]^=1;rows.append(score(w))
            lo=np.min(rows,0);hi=np.max(rows,0)
            assert np.array_equal([8*K-sum(hi-lo),sum((lo>1000)|(hi<=1000))],[a,b][t][:,i])
            tests+=1
print('PASS',tests,'next answers and both endpoints')
