"""Check canonical certificates using pairwise wins and subset propagation."""
from frontier import validate, digest, encode, bits


def verify(a, packet):
    n,m = validate(a)
    y = sum(v<<i for i,v in enumerate(a['labels']))
    all_rows = (1<<n)-1
    failed = [0]*(1<<n)
    edges = [[] for _ in range(m)]
    for j,(left,right) in enumerate(a['pairs']):
        def sign(z):
            gain = sum((left[i]>left[k])+(left[i]>=left[k])
                       -(right[i]>right[k])-(right[i]>=right[k])
                       for i in bits(z) for k in bits(all_rows^z))
            return 50*gain > z.bit_count()*(n-z.bit_count())
        ref = sign(y)
        for f in range(1,1<<n):
            if sign(y^f)!=ref:
                failed[f] |= 1<<j
    # Unknown rows U allow every flip F contained in U.
    for u in range(1,1<<n):
        inherited = 0
        for i in bits(u):
            inherited |= failed[u^(1<<i)]
        for j in bits(failed[u] & ~inherited):
            edges[j].append(u)
        failed[u] |= inherited

    masks = sorted(range(1<<n), key=int.bit_count)
    witness = [next(r for r in masks if not failed[all_rows^r]&c) for c in range(1<<m)]
    cost = list(map(int.bit_count,witness))
    frontier, intervals = [], {}
    for b in range(n+1):
        feasible = [c for c,t in enumerate(cost) if t<=b]
        c = max(feasible,key=lambda h:(h.bit_count(),h))
        frontier.append(dict(budget=b,count=c.bit_count(),coalition=c,rows=witness[c]))
        for h,t in enumerate(cost):
            if t>b and all(h^(1<<i) in feasible for i in bits(h)):
                intervals.setdefault(h,[]).append(b)
    conflicts = [dict(coalition=h,first=min(bs),last=max(bs),required=cost[h],
                      rows=witness[h],deletions=[witness[h^(1<<i)] for i in bits(h)])
                 for h,bs in sorted(intervals.items())]
    expected = dict(version=2,archive=digest(a),flips=edges,minimum=cost,
                    frontier=frontier,conflicts=conflicts)
    if encode(packet)!=encode(expected):
        raise ValueError('invalid proof')
