import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from frontier import *
from prior import screen

def panels(seed,count,n,m):
    rng = random.Random(seed)
    for _ in range(count):
        yield dict(labels=rng.choices(range(2),k=n),
                   pairs=[[rng.choices(range(4),k=n) for _ in range(2)] for _ in range(m)])

def oracle(a):
    n,m = validate(a)
    def wins(row,z):
        return sum((row[i]>row[j])+(row[i]>=row[j])
                   for i in bits(z) for j in bits(((1<<n)-1)^z))
    def mask(z):
        return sum(1<<i for i,(l,r) in enumerate(a['pairs'])
                   if 50*(wins(l,z)-wins(r,z))>z.bit_count()*(n-z.bit_count()))
    v = [mask(z) for z in range(1<<n)]
    y = sum(t<<i for i,t in enumerate(a['labels']))
    costs = [n+1]*(1<<m)
    for rows in range(1<<n):
        cert = (1<<m)-1
        for z,t in enumerate(v):
            if not (z^y)&rows:
                cert &= ~(t^v[y])
        for c in range(1<<m):
            if c&cert==c:
                costs[c]=min(costs[c],rows.bit_count())
    return costs

if __name__=='__main__':
    out = Path('results/E249')
    with ThreadPoolExecutor(1) as pool:
        future = pool.submit(screen)
        multi = 0
        for a in panels(249,100,7,4):
            p = solve(a)
            costs = oracle(a)
            assert p['minimum']==costs
            for b,row in enumerate(p['frontier']):
                assert row['count']==max(c.bit_count() for c,t in enumerate(costs) if t<=b)
                actual = {x['coalition'] for x in p['conflicts'] if x['first']<=b<=x['last']}
                expected = {c for c,t in enumerate(costs) if t>b and
                            all(costs[h]<=b for h in range(c) if h&c==h)}
                assert actual==expected
                multi += sum(c.bit_count()>1 for c in actual)
        (out/'prior.json').write_bytes(encode(future.result()))
        (out/'summary.json').write_bytes(encode(dict(budgets=800,coalition_budgets=12800,multi=multi)))
