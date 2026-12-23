"""E010. Sensitivity of fixed-panel empirical AUROC ordering to shared label errors."""
import csv
import hashlib
import itertools
from pathlib import Path
import sys

import numpy as np
import rdata
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.stats import rankdata

HASH = dict(Franken="97c209b5353a452d8ba4590bc95ca165428d34dc90a0716c8f39e33e24f5e25e",
            VanDyke="b115ac6e9f2e93439a61c1c0498f51a1d8fc77ebf92e8821e6a3f9f8b6ad5ca6")


def safe(w, margin, audit, k, r):
    # For each contrast keep at most r largest audited losses, then top k overall.
    losses = np.concatenate([w[:,~audit],np.sort(w[:,audit],axis=1)[:,::-1][:,:r]],axis=1)
    return np.all(np.sort(losses,axis=1)[:,::-1][:,:k].sum(1)<margin)


def solve(w, margin, k, r):
    n = w.shape[1]
    if not safe(w,margin,np.ones(n,bool),k,r):
        return None
    # Dualize the worst-case uniform budget with a nested audited quota.
    m = n+len(w)*(n+2)
    rows, rhs = [], []
    for j,weights in enumerate(w):
        a = n+j*(n+2)
        row = np.zeros(m)
        row[a:a+n+2] = np.r_[k,r,np.ones(n)]
        rows.append(row)
        rhs.append(margin[j]-1)
        for i,value in enumerate(weights):
            if value==0:
                continue
            row = np.zeros(m)
            row[[a,a+2+i,i]] = [-1,-1,-value]
            rows.append(row)
            rhs.append(-value)
            row = row.copy()
            row[i],row[a+1] = 0,-1
            rows.append(row)
            rhs.append(-value)
    binary = np.arange(m)<n
    res = milp(binary.astype(float),integrality=binary,
               bounds=Bounds(np.zeros(m),np.where(binary,1,np.inf)),
               constraints=LinearConstraint(np.stack(rows),-np.inf,rhs),
               options={'mip_rel_gap':0,'time_limit':30})
    if not res.success:
        raise RuntimeError(res.message)
    x = res.x[:n]>.5
    assert safe(w,margin,x,k,r)
    return x.sum()


def check():
    rng = np.random.default_rng(47)
    binary = np.array(list(itertools.product([False,True],repeat=7)))
    for _ in range(12):
        w = rng.integers(0,12,(3,7))
        m = rng.integers(10,33,3)
        for r in (0,1):
            bad = binary[(binary.sum(1)<=3)&((binary@w.T)>=m).any(1)]
            feasible = binary[((binary.astype(int)@bad.T)>r).all(1)]
            optimum = feasible.sum(1).min() if len(feasible) else None
            assert solve(w,m,3,r)==optimum


def run(key):
    path = Path(sys.argv[1])/(key+'.RData')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==HASH[key]
    df = rdata.read_rda(path)[key]
    assert df.groupby('case',observed=True).truth.nunique().eq(1).all()
    table = df.pivot(index='case',columns=['treatment','reader'],values='rating').sort_index(axis=1)
    assert not table.isna().any().any()
    y = df.drop_duplicates('case').set_index('case').loc[table.index,'truth'].to_numpy(int)
    scores = table.to_numpy(float).T.reshape(2,-1,len(y))
    ranks = 2*rankdata(scores,axis=-1)
    d = (ranks[1]-ranks[0]).astype(int)
    den = y.sum()*(1-y).sum()
    delta = d@y/(2*den)
    # Independently check all per-reader contrasts using pairwise comparisons.
    pairs = scores[:,:,y==1,None] - scores[:,:,None,:][:,:,:,y==0]
    direct = ((pairs>0)+.5*(pairs==0)).mean((2,3))
    np.testing.assert_allclose(delta,direct[1]-direct[0],atol=1e-12)
    full = d.sum(0)
    orient = np.sign(full@y)
    for panel,coef in [('mean',full[None,:]),('mean_and_loo',np.vstack([full,full-d]))]:
        coef = coef*orient
        margins = coef@y
        losses = np.maximum(0,coef*(2*y-1))
        order = np.argsort(-losses[0],kind='stable')
        for k in [1,2,3,5]:
            assert k<min(y.sum(),len(y)-y.sum())
            for r in [0,1]:
                result = solve(losses,margins,k,r)
                sorted_cost = None
                if result is not None:
                    selected = np.zeros(len(y),bool)
                    for i in range(len(y)+1):
                        if safe(losses,margins,selected,k,r):
                            sorted_cost = i
                            break
                        selected[order[i]] = True
                    assert result<=sorted_cost
                fragility = 0 if margins.min()<=0 else next((i for i in range(1,min(y.sum(),len(y)-y.sum()))
                              if not safe(losses,margins,np.zeros(len(y),bool),i,0)),None)
                yield [key,len(y),y.sum(),len(d),round(delta.mean(),6),panel,fragility,k,r,result,sorted_cost]


if __name__=='__main__':
    check()
    rows = [row for key in HASH for row in run(key)]
    path = Path('results/E010')
    path.mkdir(parents=True,exist_ok=False)
    with (path/'budget.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('data n positives readers delta_auc panel fragility k r optimum sorted'.split())
        writer.writerows(rows)
