"""E029. Scores scaled by 100. No prevalence or label-change quota."""
import csv, sys
from pathlib import Path
from itertools import product
import numpy as np
from scipy.stats import rankdata
from replay import load


def minimum(d, known):
    unknown=known<0
    n=len(known)
    q=int((known==1).sum())
    c=np.sort(d[:,unknown],axis=1)
    p=q+np.arange(c.shape[1]+1)
    pref=np.column_stack([np.zeros(len(d)),c.cumsum(1)])
    obj=d[:,known==1].sum(1)[:,None]+pref-p*(n-p)
    s=obj.argmin(1)
    ix=np.arange(len(d))
    padded=np.column_stack([np.full(len(d),-np.inf),c,np.full(len(d),np.inf)])
    price=np.clip(n-2*p[s],padded[ix,s],padded[ix,s+1])
    return obj[ix,s],price


def verify():
    rng=np.random.default_rng(2900)
    # Independent enumeration of every completion for every ternary partial state.
    n=8
    states=np.array(list(product((-1,0,1),repeat=n)))
    truth=np.array(list(product((0,1),repeat=n)))
    compatible=((states[:,None,:]<0)|(states[:,None,:]==truth)).all(2)
    p=truth.sum(1)
    for _ in range(50):
        a,b=rankdata(rng.integers(0,5,(2,2,n)),axis=2)
        d=100*(b-a)
        loss=truth@d.T-(p*(n-p))[:,None]
        for state,mask in zip(states,compatible):
            val,price=minimum(d,state)
            assert np.array_equal(val,loss[mask].min(0))
            # Discrete dual at this price must attain the same objective.
            dual=d[:,state==1].sum(1)+np.minimum(0,d[:,state<0]-price[:,None]).sum(1)
            dual+=((price[:,None]*(np.arange(n+1)-(state==1).sum()))-np.arange(n+1)*(n-np.arange(n+1))).min(1)
            assert np.array_equal(val,dual)


def replay(d,y,answer,policy,seed):
    known=np.full(len(y),-1)
    random_order=np.random.default_rng(seed).permutation(len(y))
    for t in range(len(y)+1):
        margin,price=minimum(d,known)
        if margin.min()>1e-7 and (known==0).any() and (known==1).any():
            assert minimum(d,answer)[0].min()>1e-7
            return t,int((known[known>=0]!=y[known>=0]).sum())
        if t==len(y):return None,None
        pool=np.flatnonzero(known<0)
        j=margin.argmin()
        if policy=='random':
            i=random_order[t]
        elif policy=='full':
            i=pool[np.abs(d[0,pool]).argmax()]
        elif policy=='max':
            i=pool[np.abs(d[:,pool]).max(0).argmax()]
        else:
            v=d[:,pool] if policy=='zero' else d[:,pool]-price[:,None]
            score=(.1+.8*y[pool])*v-np.minimum(v,0)
            i=pool[np.lexsort((pool,-score.mean(0),-score[j]))[0]]
        known[i]=answer[i]


if __name__=='__main__':
    verify()
    y,z,a,b,_=load(Path(sys.argv[1]))
    r=rankdata(b,axis=1)-rankdata(a,axis=1)
    d=100*np.vstack([r.mean(0),(r.sum(0)-r)/4])
    out=Path('results/E029')
    out.mkdir()
    with (out/'cost.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['policy','seed','images','changes_found'])
        for pol in ['price','full','max','zero','random']:
            for seed in (range(2901,2931) if pol=='random' else [0]):
                w.writerow([pol,seed,*replay(d,y,z,pol,seed)])
