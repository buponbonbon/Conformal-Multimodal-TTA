from copy import deepcopy
from E249 import panels, Path, solve, encode
from replay import verify

def mutations(p):
    for field in p:
        yield dict(p, **{field:None})
    for field in ('frontier','conflicts'):
        for key in p[field][0]:
            q = deepcopy(p)
            row = q[field][0]
            if key=='deletions':
                row[key][0] ^= 1
            else:
                row[key] += 1
            yield q
    q = deepcopy(p)
    q['minimum'][0] = False
    yield q
    q = deepcopy(p)
    q['flips'][0].append(0)
    yield q

rejected = 0
for a in panels(250,40,8,5):
    p = solve(a)
    verify(a,p)
    altered = deepcopy(a)
    altered['labels'][0] ^= 1
    for source,q in [(a,x) for x in mutations(p)]+[(altered,p)]:
        try:
            verify(source,q)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError(q)
Path('results/E250/summary.json').write_bytes(encode(dict(valid=40,rejected=rejected)))
