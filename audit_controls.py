"""E011. Deterministic controls for shared audit design."""
import csv
from pathlib import Path
import sys
import numpy as np
import rdata
from scipy.stats import rankdata
from audit_rank import HASH, safe
from hashlib import sha256


def prefix(w, margins, k, r, importance):
    selected = np.zeros(w.shape[1],bool)
    for i in np.argsort(-importance,kind='stable'):
        if safe(w,margins,selected,k,r):
            break
        selected[i] = True
    assert safe(w,margins,selected,k,r)
    return selected


def contrasts(key):
    path = Path(sys.argv[1])/(key+'.RData')
    assert sha256(path.read_bytes()).hexdigest()==HASH[key]
    df = rdata.read_rda(path)[key]
    t = df.pivot(index='case',columns=['treatment','reader'],values='rating').sort_index(axis=1)
    y = df.drop_duplicates('case').set_index('case').loc[t.index,'truth'].to_numpy(int)
    ranks = rankdata(t.to_numpy(float).T.reshape(2,-1,len(t)),axis=-1)
    d = np.rint(2*(ranks[1]-ranks[0])).astype(int)
    total = d.sum(0)
    coefs = np.vstack([total,total-d])*np.sign(total@y)
    margins = coefs@y
    assert margins.min()>0
    return np.maximum(0,coefs*(2*y-1)),margins


def verify_edge():
    # Three vertices (positive), four shared negative fillers. Edge {0,1}.
    before = np.array([1,4,7,2,3,5,6])
    after = np.array([3,6,7,1,2,4,5])
    y = np.array([1,1,1,0,0,0,0])
    d = rankdata(after)-rankdata(before)
    harm = d*(2*y-1)
    assert d@y==4 and np.all(harm<=2)
    assert [(i,j) for i in range(7) for j in range(i) if harm[i]+harm[j]>=4]==[(1,0)]


if __name__=='__main__':
    verify_edge()
    data = {key:contrasts(key) for key in HASH}
    out = Path('results/E011')
    out.mkdir(parents=True,exist_ok=False)
    with open('results/E010/budget.csv') as src, (out/'controls.csv').open('w',newline='') as dst:
        writer = csv.writer(dst,lineterminator='\n')
        writer.writerow('dataset k r optimum mean_priority max_relative union'.split())
        for row in csv.DictReader(src):
            if row['panel']=='mean' or not row['optimum']:
                continue
            key = row['data']
            k,r,opt = [int(row[c]) for c in ('k','r','optimum')]
            w,m = data[key]
            mean = prefix(w,m,k,r,w[0])
            largest = prefix(w,m,k,r,(w/m[:,None]).max(0))
            union = np.logical_or.reduce([prefix(a[None,:],np.array([b]),k,r,a) for a,b in zip(w,m)])
            assert mean.sum()==int(row['sorted']) and safe(w,m,union,k,r)
            assert opt<=min(mean.sum(),largest.sum(),union.sum())
            writer.writerow([key,k,r,opt,mean.sum(),largest.sum(),union.sum()])
