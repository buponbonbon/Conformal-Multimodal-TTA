"""Exact reader construction for disjoint k-edges. No rank formula in checker."""
from itertools import combinations, chain, islice
from pathlib import Path
import csv
import numpy as np


def check(m, k, strict):
    n = m*k
    h = 3*n
    y = np.arange(2*h)<h
    blocks = [tuple(range(i*k,(i+1)*k)) for i in range(m)]
    scores = np.zeros((2,m,2*h),dtype=np.int32)
    for i,block in enumerate(blocks):
        d = np.zeros(2*h,dtype=int)
        d[:n] = 1
        d[list(block)] = -1
        d[n:2*n] = -d[:n]
        guards = 2*n+np.array(block)[:k-int(strict and i<2)]
        d[guards] = 1
        d[guards+n] = -1
        scores[0,i] = d<0
        scores[1,i] = d>0
        scores[:,i,np.flatnonzero(d==0)[:h-(d>0).sum()]] = 1
    assert (scores.sum(2)==h).all() and y.sum()==h
    errors = chain.from_iterable(combinations(range(2*h),j) for j in range(k+1))
    count = 0
    hits = []
    while batch:=list(islice(errors,4096)):
        count += len(batch)
        z = np.tile(y,(len(batch),1))
        for j in range(1,k+1):
            rows = [i for i,f in enumerate(batch) if len(f)==j]
            if rows:
                z[np.array(rows)[:,None],[batch[i] for i in rows]] ^= True
        p = z.sum(1,keepdims=True)
        def auc_num(s):
            return (z@s.T)*(2*h-p)+((~z)@(1-s).T)*p
        delta = auc_num(scores[1])-auc_num(scores[0])
        full = delta.sum(1,keepdims=True)
        assert (full>0).all()
        loo = full-delta
        hits.extend((batch[i],j) for i,j in zip(*np.where(loo<0 if strict else loo<=0)))
    assert hits==list(zip(blocks,range(m)))
    return [m,k,strict,2*h,count,len(hits)]


out = Path("results/E020")
out.mkdir()
with (out/"checks.csv").open("w",newline="") as f:
    w = csv.writer(f,lineterminator="\n")
    w.writerow("readers k strict cases flip_sets hits".split())
    for m in range(4,9):
        for k in (2,3):
            for strict in (False,True):
                w.writerow(check(m,k,strict))
