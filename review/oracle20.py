# RUN 475 Exhaustively check review switching via direct positive-negative score comparisons.
from strong18 import Strong
from ab18 import Tail
from scipy.stats import rankdata
import numpy as np,itertools,sys,csv
from pathlib import Path
rng=np.random.default_rng(475)
bits=lambda n:np.array(list(itertools.product((0,1),repeat=n)))
worlds=bits(7)
o=np.array([1]*4+[0]*3)
rows=[]
for trial in range(24):
    score=rng.integers(4,size=(4,2,7))
    ranks=(2*rankdata(score,axis=2)).astype(int)
    d=ranks[:,0]-ranks[:,1]
    y0=rng.integers(2,size=4)
    c=rng.integers(1,5,size=7)
    direct=[]
    for w in worlds:
        wins=np.zeros((4,2),int)
        for i in np.where(w==1)[0]:
            for j in np.where(w==0)[0]:
                wins+=1+np.sign(score[:,:,i]-score[:,:,j])
        direct.append(50*(wins[:,0]-wins[:,1])>sum(w)*(7-sum(w)))
    direct=np.array(direct)
    for e,r in [(1,0),(2,1)]:
        ref,guard=[k(d,o,c,e,r) for k in (Tail,Strong)]
        def count(s,y):
            diff=worlds!=y
            ok=(diff[:,s>0].sum(1)<=e)&(diff[:,s==2].sum(1)<=r)
            v=int((direct[ok].all(0)==direct[ok].any(0)).sum())
            assert guard.val(y,s)==v
            return v
        for b in range(1,7):
            leaves=[];wins=0
            for h in bits(3):
                y=np.r_[y0,h]
                plans=[k.run(y,b,'B') for k in (ref,guard)]
                assert all((s-o)@c<=b and np.isin(s-o,[0,1]).all() for s in plans)
                u,v=[count(s,y) for s in plans]
                assert v>=u
                leaves.append(u);wins+=int(v>u)
            masked=np.r_[y0,[-1]*3]
            m=guard.oracle_pf(masked,o,b)
            assert m==max(leaves)
            safe=unsafe=0
            for a in bits(4):
                if a@c[:4]>b:continue
                v=count(o+np.r_[a,[0]*3],masked)
                assert (v>=m)==all(v>=u for u in leaves)
                if v>=m:safe+=1
                else:unsafe+=1
            rows.append([trial,e,r,b,wins,safe,unsafe])
x=np.array(rows)
assert len(rows)==288 and min(x[:,5:].sum(0))>0
with open(Path('results/E'+sys.argv[1])/'checks.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('trial e r budget wins safe unsafe'.split());w.writerows(rows)
print('PASS 2304 paths, wins safe unsafe',*x[:,4:].sum(0))
