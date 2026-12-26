from gap_check import order
import numpy as np
from functools import lru_cache
from pathlib import Path
X=(np.arange(65536)[:,None]>>np.arange(16)&1).astype(bool)
idx=np.arange(16)
count=0
for t in X:
    seq=order(t)
    if seq is None:continue
    flip=sum(1<<i for i in seq if t[idx>>i&1==1].sum()<t[idx>>i&1==0].sum())
    s=t[idx^flip]
    w=np.array([1+int(i).bit_count() for i in idx])
    @lru_cache(None)
    def best(m,v,b):
        active=idx&m==v
        if not s[active].any():return w[active].sum()
        return max([0]+[best(m|1<<i,v,b-c)+best(m|1<<i,v|1<<i,b-c) for c,i in enumerate(seq,1) if c<=b and not m>>i&1])
    for b in range(11):
        m=sum(1<<i for c,i in enumerate(seq,1) if c*(c+1)//2<=b)
        value=w[~np.isin(idx&m,idx[s]&m)].sum()
        assert value==best(0,0,b)
        count+=1
assert count==1882*11
Path('results/E150/test.txt').write_text(str(count)+' checks passed\n')
