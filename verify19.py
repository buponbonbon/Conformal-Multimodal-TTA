"""Small-instance checks, integer losses and strict positive sign."""
import csv
from itertools import product
from pathlib import Path
import numpy as np
from audit_controls import prefix, safe
from prune_controls import prune
from binary_boundary import build


def dp(w, b, k, r):
    # For each panel enumerate the feasible dual threshold pairs.
    menus = []
    for row, margin in zip(w, b):
        menu = []
        vals = sorted(set(row) | {0})
        for t in vals:
            for u in vals:
                cap = margin-1-k*t-r*(u-t)
                if u >= t and cap >= 0:
                    menu.append((cap, np.maximum(row-t,0), np.maximum(row-u,0)))
        menus.append(menu)
    best = None
    for combo in product(*menus):
        states = {tuple(c[0] for c in combo): 0}
        for i in range(w.shape[1]):
            nxt = {}
            for rem,cost in states.items():
                for x in (0,1):
                    left = tuple(a-c[x+1][i] for a,c in zip(rem,combo))
                    if min(left) >= 0:
                        nxt[left] = min(nxt.get(left, np.inf), cost+x)
            states = nxt
        if states:
            best = min(min(states.values()), np.inf if best is None else best)
    return best


def star(n,center):
    edges = [tuple(sorted((center,i))) for i in range(n+1) if i!=center]
    y,a,b,_,_ = build(n+1,edges,2,0,False)
    d = b-a
    total = d.sum(0)
    coef = np.vstack([total,total-d])
    m = coef@y
    w = np.maximum(0,coef*(2*y.astype(int)-1))
    union = np.logical_or.reduce([prefix(p[None,:],np.array([q]),2,0,p) for p,q in zip(w,m)])
    idx = np.flatnonzero(union)
    risk = (w[:,idx]/m[:,None]).max(0)
    assert safe(w,m,np.arange(len(y))==center,2,0)
    assert not safe(w,m,np.zeros(len(y),bool),2,0)
    assert set(idx)==({center} if center==0 else set(range(n)))
    return prune(w,m,2,0,union,idx[np.argsort(risk,kind="stable")])


out = Path("results/E019")
out.mkdir()
rng = np.random.default_rng(1901)
bits = np.array(list(product((0,1),repeat=6)))
with (out/"dp.csv").open("w", newline="") as f:
    writer = csv.writer(f,lineterminator="\n")
    writer.writerow(["instance","k","r","brute","dp"])
    for i in range(40):
        w = rng.integers(0,6,(2,6))
        b = rng.integers(1,14,2)
        for k in range(1,4):
            bad = bits[(bits.sum(1)<=k)&((bits@w.T)>=b).any(1)]
            for r in range(k+1):
                ok = bits[((bits@bad.T)>r).all(1)]
                brute = ok.sum(1).min() if len(ok) else None
                ans = dp(w,b,k,r)
                assert brute == ans
                writer.writerow([i,k,r,brute,ans])
with (out/"stars.csv").open("w", newline="") as f:
    writer = csv.writer(f,lineterminator="\n")
    writer.writerow(["leaves","center_first","center_last","optimum"])
    for n in range(2,33):
        first,last = star(n,0),star(n,n)
        assert (first,last)==(1,n)
        writer.writerow([n,first,last,1])
