# RUN 420 Joint hidden recovery subset cuts against frozen retrospective plans and small exact archives.
from joint12 import *
from pathlib import Path
import pandas as pd
from scipy.stats import rankdata
out=Path('results/E'+sys.argv[1])
rng=np.random.default_rng(382)
tiny=pd.read_csv('results/E382/exact.csv')
for trial in range(32):
    R=(2*rankdata(rng.integers(4,size=(4,2,8)),axis=2)).astype(int)
    y,o=rng.integers(2,size=(2,8));c=rng.integers(1,5,size=8)
    d=R[:,0]-R[:,1]
    for (e,r),z in tiny[tiny.trial==trial].groupby(['e','r']):
        M=solve(d,y,o,c,int(e),int(r),z.budget.tolist())[0]
        data=cuts(d,y,o,c,e,r)
        for m,b,v in zip(M,z.budget,z.archive):
            assert upper12(data,m,b)>=v
print('exact checks',len(tiny))
x=pd.read_csv('results/E392b/bounds.csv').query('budget>0').drop(columns='rows')
x['uniform']=x.upper9;x['joint']=x.upper9
for name,_,y,d,_ in panels(10):
    for seed in (383,384,385):
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for (e,r),z in x[(x.panel==name)&(x.seed==seed)].groupby(['e','r']):
            M=solve(d,y,o,c,int(e),int(r),z.budget.tolist())[0]
            assert np.array_equal(M.sum(1),z.upper9)
            data=cuts(d,y,o,c,e,r)
            for m,(i,row) in zip(M,z.iterrows()):
                if row.lower9==row.upper9:continue
                for key,w in [('uniform',False),('joint',True)]:
                    x.loc[i,key]=upper12(data,m,row.budget,weighted=w)
            # a larger budget also upper bounds every smaller one
            for col in ['uniform','joint']:
                x.loc[z.index,col]=np.minimum.accumulate(x.loc[z.index,col].values[::-1])[::-1]
    print(name)
assert len(x)==3888 and x.eval('lower9<=joint<=uniform<=upper9').all()
x.to_csv(out/'joint.csv',index=False)
for key in ['uniform','joint']:
    new=(x[key]==x.lower9)&(x.upper9>x.lower9)
    pos=int((new&(x.lower9>0)).sum())
    print('PASS' if pos else 'HOLD',key,'tightened',sum(x[key]<x.upper9),'new',new.sum(),'positive',pos)
