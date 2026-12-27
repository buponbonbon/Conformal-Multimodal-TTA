"""Exact small-panel hindsight oracle. Bit zero denotes the first row or pair."""
import hashlib
import json


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(obj):
    return hashlib.sha256(encode(obj)).hexdigest()


def validate(a):
    if type(a) is not dict or set(a) != {'labels','pairs'}:
        raise ValueError('archive')
    y, pairs = a['labels'], a['pairs']
    if type(y) is not list or not 1 <= len(y) <= 12 or any(type(t)!=int or t not in (0,1) for t in y):
        raise ValueError('labels')
    if type(pairs) is not list or not 1 <= len(pairs) <= 8:
        raise ValueError('pairs')
    for pair in pairs:
        if type(pair) is not list or len(pair)!=2:
            raise ValueError('pair')
        for row in pair:
            if type(row) is not list or len(row)!=len(y) or any(type(t)!=int or abs(t)>2**53-1 for t in row):
                raise ValueError('scores')
    return len(y), len(pairs)


def bits(mask):
    return [i for i in range(mask.bit_length()) if mask >> i & 1]


def ranks(row):
    return [sum((x>z)+(x>=z) for z in row) for x in row]


def solve(a):
    n,m = validate(a)
    truth = sum(t << i for i,t in enumerate(a['labels']))
    danger = []
    for left,right in a['pairs']:
        d = [x-y for x,y in zip(ranks(left), ranks(right))]
        def outcome(z):
            p = z.bit_count()
            return 50*sum(d[i] for i in bits(z)) > p*(n-p)
        target = outcome(truth)
        flips = []
        for f in range(1,1<<n):
            if outcome(truth^f)!=target and all(h&f != h for h in flips):
                flips.append(f)
        danger.append(flips)

    # Best witness per certified mask, then minimum over supersets.
    best = [(n+1,0)]*(1<<m)
    for r in range(1<<n):
        c = sum(1<<i for i,edges in enumerate(danger) if all(r&e for e in edges))
        best[c] = min(best[c], (r.bit_count(),r))
    for i in range(m):
        for c in range(1<<m):
            best[c] = min(best[c],best[c | (1<<i)])
    frontier = []
    for b in range(n+1):
        k,c = max((c.bit_count(),c) for c,(cost,r) in enumerate(best) if cost<=b)
        frontier.append(dict(budget=b,count=k,coalition=c,rows=best[c][1]))
    conflicts = []
    for c in range(1,1<<m):
        start = max(best[c^(1<<i)][0] for i in bits(c))
        cost,r = best[c]
        if start<cost:
            conflicts.append(dict(coalition=c,first=start,last=cost-1,
                                  required=cost,rows=r,
                                  deletions=[best[c^(1<<i)][1] for i in bits(c)]))
    return dict(version=2,archive=digest(a),flips=danger,minimum=[x for x,r in best],
                frontier=frontier,conflicts=conflicts)
