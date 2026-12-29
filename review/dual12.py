# RUN 423 Check weighted exclusions via dual prices and compare matched no-reserve aggregation.
from joint12 import *
from pathlib import Path
import pandas as pd
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E420/joint.csv')
x['control']=x.upper9
certs=[]
def check(data,m,B,k):
    a,t,c=data
    w=[]
    for row in a:
        ids=np.argsort(-row*(60//c))
        j=ids[min(len(ids)-1,c[ids].cumsum().searchsorted(B))]
        w.append(max(1,1000000*c[j]//max(1,row[j])))
    total=0
    for J in itertools.combinations(np.flatnonzero(m),k+1):
        for weights in [np.ones(len(t),int),np.array(w)]:
            z=np.zeros_like(t)
            z[list(J)]=weights[list(J)]
            v=z@a
            unit=v*(60//c)
            # Each price unit has an integer density in sixtieths.
            expanded=np.repeat(unit,c)
            price=0 if B>=len(expanded) else int(-np.partition(-expanded,B)[B])
            if price*B+np.maximum(60*v-price*c,0).sum()<60*(z@t):
                total+=1
                break
        else:return None
    return total
for name,_,y,d,_ in panels(10):
    for seed in (383,384,385):
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for (e,r),z in x[(x.panel==name)&(x.seed==seed)].groupby(['e','r']):
            M=solve(d,y,o,c,int(e),int(r),z.budget.tolist())[0]
            data=cuts(d,y,o,c,e,r)
            a,t,h=data
            p=int(y.sum());F=50*(d@y)-p*(len(y)-p)
            G=np.maximum(0,np.where(F>0,1,-1)[:,None]*(50*d+2*p-len(y))*(2*y-1)-(F>0)[:,None]*(sum(o==0)+e))
            null=(G[:,o==0],t,h)
            for j,(i,row) in enumerate(z.iterrows()):
                if row.lower9<row.upper9:x.loc[i,'control']=upper12(null,M[j],row.budget)
                if row.joint<row.upper9:
                    for u in range(j,len(z)):
                        count=check(data,M[u],int(z.budget.iloc[u]),int(row.joint))
                        if count is not None:
                            certs.append([i,u-j,count]);break
                    else:raise AssertionError(i)
            x.loc[z.index,'control']=np.minimum.accumulate(x.loc[z.index,'control'].values[::-1])[::-1]
pd.DataFrame(certs,columns=['index','forward','subsets']).to_csv(out/'proof.csv',index=False)
assert len(certs)==621 and x.eval('lower9<=control<=upper9').all()
x['source']=x.panel.str.rsplit('_',n=2).str[0]
x['closed']=(x.joint==x.lower9)&(x.lower9<x.upper9)
x['zero']=x.closed&(x.lower9==0)
x['null']=(x.control==x.lower9)&(x.lower9<x.upper9)
x['either']=x[['joint','control']].min(axis=1)
x['tight']=x.joint<x.upper9
x['gap']=x.joint-x.lower9
x['gain']=x.upper9-x.joint
for key in ['budget','source','e']:
    x.groupby(key)[['closed','zero','null','tight','gap','gain']].sum().to_csv(out/(key+'.csv'))
print('sources',x[x.closed].source.nunique(),'control',x.null.sum(),'overlap',sum(x.closed&x.null),'gain',x.gain.sum(),'gap',x.gap.sum(),'better control',sum(x.control<x.joint))
g=x.groupby(['panel','seed','e','r'])
print('control nonnested',sum(x.control<x.joint))
assert (g.joint.diff().fillna(0)>=0).all()
print('PASS verified',len(certs),'tightenings via',sum(z[2] for z in certs),'dual tests')
