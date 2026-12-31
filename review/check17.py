# RUN 445b Return a trivial lower bound for empty purchase sets, repeat unchanged grid.
# RUN 445 Check all 15 nonempty subsets of tiny instances and replay real LP certificates with fractions.
from cover17 import separate
from joint12 import *
from scipy.stats import rankdata
rng=np.random.default_rng(445)
bits=np.array(list(itertools.product(range(2),repeat=8)))
checks=0;queries=0
for trial in range(48):
    S=rng.integers(5,size=(4,2,8))
    R=(2*rankdata(S,axis=2)).astype(int)
    d=R[:,0]-R[:,1]
    y,o=rng.integers(2,size=(2,8))
    c=[np.where(o,1,5),np.where(o,5,1),rng.integers(1,6,size=8)][trial%3]
    # Direct positive-negative wins including half ties, strict 0.01 margin
    pred=[]
    for z in bits:
        diff=S[:,:,z==1][:,:,:,None]-S[:,:,z==0][:,:,None,:]
        wins=((diff>0)*2+(diff==0)).sum((2,3))
        pred.append(50*(wins[:,0]-wins[:,1])>z.sum()*(8-z.sum()))
    flipped=bits!=y
    disagree=np.array(pred)!=pred[int(y@2**np.arange(7,-1,-1))]
    fee=bits@c
    for e,r in [(1,0),(1,1),(3,0),(3,1)]:
        state=o+bits
        legal=((state>0).astype(int)@flipped.T<=e)&((state==2).astype(int)@flipped.T<=r)
        certified=~(legal@disagree)
        data=cuts(d,y,o,c,e,r)
        a,t,_=data
        assert ((bits[:,o==0]@a.T>=t)|~certified).all()
        checks+=len(bits)
        for k in range(1,16):
            mask=np.array([(k>>j)&1 for j in range(4)],bool)
            w,lb=separate(data,mask,0)
            ok=certified[:,mask].all(axis=1)
            if ok.any():assert lb<=fee[ok].min()
            queries+=1
print('All tiny checks',checks,queries)
import json,pandas as pd
from fractions import Fraction as F
from pathlib import Path
from independent import bounds
pfs=json.loads(Path('results/E444/proofs.json').read_text())
x=pd.read_csv('results/E392b/bounds.csv',keep_default_na=False).query('budget>0').reset_index(drop=True)
total=0
for name,_,y,d,_ in panels(10):
    for proof in pfs:
        row=x.iloc[proof['index']]
        if row.panel!=name:continue
        rng=np.random.default_rng(row.seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        s=o.copy()
        ids=list(map(int,row.rows.split()))
        assert len(set(ids))==len(ids) and sum(c[ids])<=row.budget
        s[ids]+=1
        lo,hi=bounds(d,y,s,row.e,row.r)
        assert sum((lo>0)|(hi<=0))==row.lower9
        mask=solve(d,y,o,c,int(row.e),int(row.r),[row.budget])[0][0]
        assert mask.sum()==row.lower9+1
        a,t,h=cuts(d,y,o,c,row.e,row.r)
        weights={j:F(v,10**8) for j,v in proof['weights']}
        assert all(mask[j] and t[j]>0 and w>=0 for j,w in weights.items())
        lb=sum(weights.values())
        for i,cost in enumerate(h):
            v=sum(w*min(1,F(int(a[j,i]),int(t[j]))) for j,w in weights.items())
            lb-=max(0,v-int(cost))
        assert lb>=proof['minimum']>row.budget
        total+=1
        print(name,row.e,row.r,row.lower9,float(lb))
assert total==len(pfs)
print('PASS',total,'exact rational replays and',queries,'tiny subset checks')
