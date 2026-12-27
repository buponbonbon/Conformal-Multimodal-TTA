"""Explicit dual witness, no numerical optimization."""
from prelabel import contrasts,check,W
from itertools import product
import numpy as np
for n in (32,160,2400):
    x=np.repeat(list(product((0,1),repeat=5)),n//32,axis=0).T
    d=contrasts(np.vstack((x,1-x)),[(i,i+5) for i in range(5)])
    assert np.array_equal(d,n*(2*x-1))
    a,b,c=check(d,[[W//(5*n)]*5]+[[W//(3*n)]*5]*32)
    print(n,a,b,c,c-b)
    assert a==b==(n*n//2-n*n//200+n-1)//n and c> b
    if n==2400:assert c>=1630
