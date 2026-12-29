# RUN 415b Independently check first attainable grid brackets using the last excluded budget and exact zero-budget endpoint.
import csv
from collections import defaultdict
g=defaultdict(dict)
key=lambda r:tuple(r[k] for k in ('panel','seed','e','r'))
for r in csv.DictReader(open('results/E392b/bounds.csv')):
    g[key(r)][int(r['budget'])]=r
grid=[0,128,256,512,768,1024,1536]
seen=set()
for t in csv.DictReader(open('results/E414/targets.csv')):
    k=key(t)
    j=int(t['target'])
    assert (k,j) not in seen
    seen.add((k,j))
    a=g[k]
    assert sorted(a)==grid
    for b in grid:
        z=a[b]
        assert int(z['lower9'])<=int(z['upper9'])<=int(z['upper'])<=int(z['ceiling'])
    for field,col in [('reserve','upper9'),('split','upper'),('feasible','lower9')]:
        values=[int(a[b][col if b else 'lower9']) for b in grid]
        assert sorted(values)==values
        excluded=sum(v<j for v in values)
        assert t[field]==(list(map(str,grid))+['beyond'])[excluded]
assert len(seen)==6480
print('PASS 6480 independent inverse checks with exact zero endpoint')
