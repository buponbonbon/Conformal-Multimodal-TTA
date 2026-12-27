# RUN 282 Seed 282. 100 small panels n7 m5 with ties, original v2 oracle and all budgets.
from engine import *
import sys
sys.path.insert(0,'v2')
from E249 import oracle,panels
for a in panels(282,100,7,5):
    costs=oracle(a)
    p=solve(a,5,3)
    for b in range(8):
        opt=max(c.bit_count() for c,t in enumerate(costs) if t<=b)
        assert p['lo'][b]<=opt<=p['hi'][b]
    assert all(costs[c]>last for c,last in p['cuts'])
print('PASS 800 budgets and all cut lifetimes versus direct pairwise oracle')
