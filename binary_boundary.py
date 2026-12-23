"""E017: verify binary balanced AUROC gadgets by sensitivity/specificity counts."""
import csv
from itertools import combinations, chain, islice
from pathlib import Path
import numpy as np


def subsets(n, k):
    return chain.from_iterable(combinations(range(n),i) for i in range(k+1))


def build(v, edges, k, r, strict):
    # Vertex, common, then edge-specific positive cases.
    width = k-2-r
    m = v+r+width*len(edges)
    blocks = [tuple(sorted(e+tuple(range(v,v+r))+tuple(range(v+r+j*width,v+r+(j+1)*width))))
              for j,e in enumerate(edges)]
    # m positive companions, 2k positive guards, equally many negatives as positives.
    h = 2*m+2*k
    y = np.arange(2*h)<h
    a,b = [],[]

    def swap(up,down):
        assert len(up)==len(down) and set(up).isdisjoint(down)
        free = sorted(set(range(2*h))-set(up)-set(down))
        shared = free[:h-len(up)]
        for dst,extra in ((a,down),(b,up)):
            z = np.zeros(2*h,dtype=np.int32)
            z[shared+list(extra)] = 1
            assert z.sum()==h
            dst.append(z)

    swap(range(m),range(m,2*m))
    for i in range(2*k):
        swap([2*m+i],[h+i])
    for block in blocks:
        u = [m+i for i in block]+([2*m] if strict else [])
        d = list(block)+([h] if strict else [])
        swap(u,d)
        swap(d,u)
    return y,np.array(a),np.array(b),blocks,m


def check(v,edges,k,r,strict):
    y,a,b,blocks,m = build(v,edges,k,r,strict)
    bad = {}
    trials = 0
    errors = subsets(len(y),k)
    while batch:=list(islice(errors,4096)):
        trials += len(batch)
        truth = np.tile(y,(len(batch),1))
        for i,f in enumerate(batch):
            truth[i,list(f)] ^= True
        npos = truth.sum(1,keepdims=True)
        nneg = len(y)-npos

        def numerator(scores):
            # Twice AUROC times P*N, because binary AUROC equals balanced accuracy.
            return (truth@scores.T)*nneg + ((~truth)@(1-scores).T)*npos

        delta = numerator(b)-numerator(a)
        total = delta.sum(1,keepdims=True)
        assert (total>0).all()
        loo = total-delta
        for i,j in zip(*np.where(loo<0 if strict else loo<=0)):
            assert batch[i] not in bad
            bad[batch[i]]=j
    assert bad=={block:1+2*k+2*j for j,block in enumerate(blocks)}
    tau = next(len(s) for s in subsets(v,v) if all(set(s).intersection(e) for e in edges))
    # No other cases occur in a violating set.
    cost = next(len(s) for s in subsets(m,m)
                if all(len(set(s).intersection(e))>r for e in bad))
    assert cost==tau+r
    return trials


if __name__=='__main__':
    results = []
    for strict in (False,True):
        for k in (2,3,4):
            for r in range(k-1):
                for v in range(2,8-k):
                    edges = list(combinations(range(v),2))
                    counts = [check(v,[edges[j] for j in s],k,r,strict)
                              for s in subsets(len(edges),len(edges)) if s]
                    results.append([strict,k,r,v,len(counts),sum(counts)])
    out = Path('results/E017')
    out.mkdir(parents=True,exist_ok=False)
    with (out/'checks.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['strict_reversal','k','r','vertices','graphs','error_sets'])
        writer.writerows(results)
    print(np.sum(np.array(results)[:,4:],axis=0))
