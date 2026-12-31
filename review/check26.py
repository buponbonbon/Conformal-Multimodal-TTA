# RUN 513b Use immutable keys for exhaustive lookup.
# RUN 513 Independent global repeat vectors versus factored comparison.
from itertools import combinations,product
from pathlib import Path
import random
rng=random.Random(513)
src=Path('review/guard26.py').read_text()
exec(src[src.index('def gap'):src.index('class Guard')])
n=strict=unsafe=0
for j in range(200):
    A,B=[{i for i in range(8) if rng.randrange(2)} for _ in range(2)]
    def table(X):
        return {frozenset(u):rng.randrange(11) for i in range(3) for u in combinations(sorted(X),i)}
    a,b=table(A),table(B)
    for k in range(3):
        v=gap(A,B,k,a.get,b.get)
        checks=[]
        for bits in product([0,1],repeat=8):
            f=frozenset(i for i,t in enumerate(bits) if t)
            if max(len(A&f),len(B&f))<=k:checks.append(a[f&A]-b[f&B])
        assert min(checks)==v
        naive=min(t for u,t in a.items() if len(u)<=k)-max(t for u,t in b.items() if len(u)<=k)
        strict+=naive<0<=v
        unsafe+=v<0<=a[frozenset()]-b[frozenset()]
        n+=1
print('PASS exact gaps',n,'additional accepts',strict,'unsafe confirmation',unsafe)
