from competitors import *
from itertools import product
from pathlib import Path
import json
stats=dict(cases=0,positive=0,sharp=0,ordered=0)
for t in product(range(2),repeat=8):
 for p in product([1,2,3],repeat=3):
    tree=Tree(t,p)
    def value(i,j,k):
        groups={}
        for x,w in enumerate(tree.weights):
            h=x>>i&1
            key=h,x>>(k if h else j)&1
            a,b=groups.get(key,(0,0));groups[key]=a+w,b+t[x]
        return sum(a for a,b in groups.values() if b==0)
    d={(i,j,k):value(i,j,k) for i,j,k in product(range(3),repeat=3) if i!=j and i!=k}
    A=max(d.values());F=max(x for (i,j,k),x in d.items() if j==k)
    assert tree.plan(2,'DP')[0]==A and tree.fixed(2)[0]==F
    assert 0<=A-F<=16
    stats['cases']+=1;stats['positive']+=A>F;stats['sharp']+=A-F==16
    vals=[]
    for method in external:
        v,node,_=tree.plan(2,method)
        assert v==tree.mass(node,2)<=A
        vals.append(node)
    if tree.fair:
        assert len(set(vals))==1
        if tree.prefix() is not None:
            assert tree.plan(2,'DP',tree.prefix())[0]==A==tree.mass(vals[0],2)
            stats['ordered']+=1
    tree.clear()
print(stats)
Path('results/E153/grid.json').write_text(json.dumps(stats)+'\n')
