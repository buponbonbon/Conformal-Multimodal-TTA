"""Direct counter-completions, independent of the hitting-set solver."""
import sys
from E249 import panels,solve,oracle
from frontier import bits
from replay import verify

k=int(sys.argv[1])
counts=[0,0,0]
for a in panels(k,30,7,5):
    if k==257:
        a['pairs'][0]=a['pairs'][1]
        a['pairs'][2]=a['pairs'][1][::-1]
        a['pairs'][3]=[[0]*7,[0]*7]
    if k==258:
        a['labels']=[int(counts[0]%2)]*7
    p=solve(a)
    verify(a,p)
    costs=oracle(a)
    assert p['minimum']==costs
    assert [x['count'] for x in p['frontier']]==[max(c.bit_count() for c,t in enumerate(costs) if t<=b) for b in range(8)]
    y=sum(t<<i for i,t in enumerate(a['labels']))
    def result(z):
        def wins(row):
            return sum((row[i]>row[j])+(row[i]>=row[j]) for i in bits(z) for j in bits(127^z))
        return sum(1<<j for j,(l,r) in enumerate(a['pairs'])
                   if 50*(wins(l)-wins(r))>z.bit_count()*(7-z.bit_count()))
    truth=result(y)
    failures=[result(y^f)^truth for f in range(128)]
    def valid(c,r,b):
        return r.bit_count()<=b and all(not (c&bad) for f,bad in enumerate(failures) if not f&r)
    for x in p['conflicts']:
        c=x['coalition']
        assert valid(c,x['rows'],x['required'])
        assert x['last']+1==costs[c]==x['required']
        assert x['first']==max(costs[c^(1<<i)] for i in bits(c))
        for i,r in zip(bits(c),x['deletions'],strict=True):
            assert valid(c^(1<<i),r,x['first'])
            counts[2]+=1
        for r in range(128):
            if r.bit_count()<=x['last']:
                assert not valid(c,r,x['last'])
        counts[1]+=1
    counts[0]+=1
assert counts[1]>0
print('PASS panels %d explanations %d deletion witnesses %d'%tuple(counts))
