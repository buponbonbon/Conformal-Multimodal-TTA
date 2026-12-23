"""E012: direct pairwise AUROC check, independent of rank sums and the MILP."""
from itertools import combinations
from pathlib import Path
import csv
import numpy as np


def check(v, ordinal):
    # v vertices, 4 positive fillers, 4 positive and 4 negative guards.
    n = (v+14)//3*3 if ordinal else v+12
    y = np.arange(n)<v+8
    edges = list(combinations(range(v),2))
    readers = []

    def add(blocks):
        # Each block lists indices occupying consecutive levels in A and B.
        a = np.full(n,-1)
        b = a.copy()
        for before,after in blocks:
            assert sorted(before)==sorted(after)
            start = 0 if ordinal else (a>=0).sum()
            a[before] = np.arange(start,start+len(before))
            b[after] = np.arange(start,start+len(after))
        for row in (a,b):
            if ordinal:
                free = np.repeat(np.arange(3),n//3-np.bincount(row[row>=0],minlength=3))
            else:
                free = np.arange((row>=0).sum(),n)
            row[row<0] = free
        assert np.array_equal(np.sort(a),np.sort(b))
        readers.append([a,b])

    for i in range(4):
        p,q = v+4+i,v+8+i
        add([([p,q],[q,p])])
    for edge in edges:
        add([([v+2*i,v+2*i+1,u],[u,v+2*i,v+2*i+1]) for i,u in enumerate(edge)])
        for h in range(2):
            add([([u,v+2*i+h],[v+2*i+h,u]) for i,u in enumerate(edge)])

    # Twice the difference in pairwise win counts. No rank identity used.
    s = np.array(readers)
    pair = np.sign(s[:,:,:,None]-s[:,:,None,:])
    flips = [f for k in (0,1,2) for f in combinations(range(n),k)]
    labels = np.tile(y,(len(flips),1))
    for i,f in enumerate(flips):
        labels[i,list(f)] ^= True
    comparisons = (labels[:,:,None] & ~labels[:,None,:]).reshape(len(flips),-1)
    delta = comparisons @ (pair[:,1]-pair[:,0]).reshape(len(readers),-1).T
    audits = [set(a) for k in range(v+1) for a in combinations(range(v),k)]
    for bits in range(1<<len(edges)):
        active = [i for i in range(len(edges)) if bits>>i&1]
        chosen = [*range(4),*(4+3*i+h for i in active for h in range(3))]
        vals = delta[:,chosen]
        total = vals.sum(axis=1)
        assert (total>0).all()
        fail,omitted = np.where(total[:,None]-vals<=0)
        actual = [(flips[i],chosen[j]) for i,j in zip(fail,omitted)]
        expected = [(edges[i],4+3*i) for i in active]
        assert actual==expected, (v,ordinal,bits,actual,expected)
        # With r=0 no nonvertex case can block an edge.
        costs = [next(len(a) for a in audits if all(a.intersection(e) for e in bad))
                 for bad in ([e for e,_ in actual],[edges[i] for i in active])]
        assert costs[0]==costs[1]
    return v, 'three_levels' if ordinal else 'strict', n, 1<<len(edges), len(flips)


if __name__=='__main__':
    rows = [check(v,mode) for v in range(1,6) for mode in (False,True)]
    out = Path('results/E012')
    out.mkdir(parents=True,exist_ok=False)
    with (out/'checks.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['vertices','ratings','cases','graphs','flip_sets_per_graph'])
        w.writerows(rows)
