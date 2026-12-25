import numpy as np
from functools import lru_cache
from itertools import combinations
from pathlib import Path
def order(t):
    n=len(t).bit_length()-1
    idx=np.arange(len(t))
    effect=[int(t[idx>>i&1==1].sum())-int(t[idx>>i&1==0].sum()) for i in range(n)]
    seq=sorted(range(n),key=lambda i:-abs(effect[i]))
    s=t[idx^sum(1<<i for i,e in enumerate(effect) if e<0)]
    for i in seq:
        if (s>s[idx|1<<i]).any():return None
    for a,b in zip(seq,seq[1:]):
        if (s[(idx|1<<b)&~(1<<a)]>s[(idx|1<<a)&~(1<<b)]).any():return None
    return seq
def frontier(t):
    # Last dimension enumerates all possible answer vectors in little-endian order.
    n=t.shape[-1].bit_length()-1
    @lru_cache(None)
    def adaptive(mask,v):
        ids=[j for j in range(1<<n) if j&mask==v]
        a=(~t[...,ids].any(axis=-1)).astype(int)*len(ids)
        if len(ids)==1:return a[...,None]
        tail=np.maximum.reduce([adaptive(mask|1<<i,v)+adaptive(mask|1<<i,v|1<<i)
                          for i in range(n) if not mask>>i&1])
        return np.concatenate([a[...,None],tail],axis=-1)
    def fixed(sub):
        mask=sum(1<<i for i in sub)
        a=t.reshape(t.shape[:-1]+(2,)*n)
        return (~a.any(axis=tuple(-i-1 for i in range(n) if not mask>>i&1))).reshape(t.shape[:-1]+(-1,)).sum(-1)*(1<<(n-len(sub)))
    A=adaptive(0,0)
    F=np.stack([np.maximum.reduce([fixed(s) for s in combinations(range(n),b)]) for b in range(n+1)],axis=-1)
    adaptive.cache_clear()
    return A,F,fixed
if __name__=='__main__':
    X=(np.arange(65536)[:,None]>>np.arange(16)&1).astype(bool)
    A,F,f=frontier(X)
    assert (A>=F).all()
    count=0
    for i,t in enumerate(X):
        seq=order(t)
        if seq is not None:
            count+=1
            assert np.array_equal(A[i],F[i])
            assert all(A[i,b]==f(seq[:b])[i] for b in range(5))
    s=f'ordered {count}, zero gap {int((A==F).all(axis=1).sum())}, max gaps {(A-F).max(axis=0).tolist()} out of 16'
    print(s)
    Path('results/E146/test.txt').write_text(s+'\n')
