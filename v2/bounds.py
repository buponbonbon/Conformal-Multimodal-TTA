"""Scalable in rows, exponential in comparisons. Unit-weight cover certificates."""
from itertools import combinations, accumulate
from bisect import bisect_left
import numpy as np


def bracket(d,y,order):
    m,n = d.shape
    if sorted(order)!=list(range(n)):
        raise ValueError('order')
    p = int(y.sum())
    positive = 50*(d@y)>p*(n-p)
    gain = np.maximum(0,d*(2*y-1)*np.where(positive,1,-1)[:,None])
    need = abs(d).sum(1)//2 + np.where(positive,1,-(n*n//200))
    cuts = []
    for size in (1,2):
        for group in combinations(range(m),size):
            idx = list(group)
            total = int(need[idx].sum())
            prefix = list(accumulate(sorted(map(int,gain[idx].sum(0)),reverse=True),initial=0))
            b = bisect_left(prefix,total)
            if b:
                cuts.append(dict(mask=sum(1<<i for i in group),last=b-1,
                                 required_gain=total,available=prefix[b-1]))

    def resolved(j,b):
        fixed = order[:b]
        free = np.sort(d[j,order[b:]])
        t = y[fixed].sum()+np.arange(n-b+1)
        base = 50*(d[j,fixed]@y[fixed])-t*(n-t)
        delta = np.cumsum(free if positive[j] else free[::-1])
        values = base+50*np.r_[0,delta]
        return values.min()>0 if positive[j] else values.max()<=0

    first = []
    for j in range(m):
        l,h = -1,n
        while h-l>1:
            mid = (l+h)//2
            if resolved(j,mid):
                h = mid
            else:
                l = mid
        first.append(h)
    # Earliest budget at which each size survives every retained cut.
    start = [n+1]*(m+1)
    for c in range(1<<m):
        b = max((x['last']+1 for x in cuts if x['mask']&c==x['mask']),default=0)
        start[c.bit_count()] = min(start[c.bit_count()],b)
    return cuts,first,[(sum(t<=b for t in first),max(k for k,t in enumerate(start) if t<=b))
                       for b in range(n+1)]
