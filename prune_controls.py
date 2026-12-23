"""E014: delete redundant cases from the E011 union without a MILP."""
import csv
from pathlib import Path
import numpy as np
from audit_controls import contrasts, prefix, safe, HASH


def prune(w,m,k,r,union,order):
    chosen = union.copy()
    for i in order:
        chosen[i] = False
        if not safe(w,m,chosen,k,r):
            chosen[i] = True
    assert safe(w,m,chosen,k,r)
    return int(chosen.sum())


if __name__=='__main__':
    rng = np.random.default_rng(914)
    data = {name:contrasts(name) for name in HASH}
    rows = []
    with open('results/E011/controls.csv') as f:
        for line in csv.DictReader(f):
            key = line['dataset']
            k,r = int(line['k']),int(line['r'])
            w,m = data[key]
            union = np.logical_or.reduce([prefix(a[None,:],np.array([b]),k,r,a) for a,b in zip(w,m)])
            assert union.sum()==int(line['union'])
            indices = np.flatnonzero(union)
            risk = (w[:,indices]/m[:,None]).max(0)
            single = prune(w,m,k,r,union,indices[np.argsort(risk,kind='stable')])
            runs = [prune(w,m,k,r,union,rng.permutation(indices)) for _ in range(100)]
            opt = int(line['optimum'])
            assert min(single,min(runs))>=opt
            rows.append([key,k,r,opt,union.sum(),single,min(runs),np.median(runs),max(runs),runs.count(opt)])
    out = Path('results/E014')
    out.mkdir(parents=True,exist_ok=False)
    with (out/'prune.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('dataset k r optimum union ordered random_min random_median random_max hits_of_100'.split())
        writer.writerows(rows)
