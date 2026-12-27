import numpy as np,ctypes as ct
from scipy.stats import rankdata
from pathlib import Path
lib=ct.CDLL('/tmp/repair.so')
def ptr(x):return ct.c_void_p(x.ctypes.data) if x is not None else None
def dif(B,A):return np.array(2*(rankdata(B)-rankdata(A)),dtype='i')
def exact(d,s):
    l,h=ct.c_int(),ct.c_int()
    o=np.argsort(d).astype('i')
    lib.bounds(len(s),ptr(d),ptr(o),ptr(s),ct.byref(l),ct.byref(h))
    return l.value,h.value
if __name__=='__main__':
 rng=np.random.default_rng(19501)
 n=8
 Z=(np.arange(1<<n)[:,None]>>np.arange(n))&1
 p=Z.sum(1)
 def pair(x):return ((Z@(2*(x[:,None]>x)+(x[:,None]==x)))*(1-Z)).sum(1)
 reused=0
 for trial in range(5000):
    A,B,C=rng.integers(0,7,(3,n));s=rng.integers(-1,2,n,dtype='i')
    prev=s.copy();prev[rng.random(n)<.3]=-1
    d,e=dif(B,A),dif(C,A)
    def direct(x,r):
        z=(100*(pair(x)-pair(A))-p*(n-p))[((r<0)|(Z==r)).all(1)]
        return z.min(),z.max()
    l,h=exact(d,prev)
    assert (l,h)==direct(B,prev)
    a,b=direct(C,s);assert (a,b)==exact(e,s)
    lo,hi=ct.c_int(l),ct.c_int(h)
    lib.shift(n,ptr(e),ptr(d),ptr(s),ct.byref(lo),ct.byref(hi))
    assert lo.value<=a<=b<=hi.value
    reused+=int(lo.value>0 or hi.value<=0)
 Path('results/E195/check.txt').write_text(f'5000 trials; 10000 exact bounds matched; 5000 transfers enclosed; {reused} decisive bounds\n')
