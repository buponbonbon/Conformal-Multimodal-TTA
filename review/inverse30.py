# RUN 544b Audit inverted budgets, weighted threshold separation and per-source sensitivity.
import sys,numpy as np,pandas as pd
from pathlib import Path
from itertools import product
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E541/paired.csv')
old=pd.read_csv('results/E432/targets.csv',na_values=['beyond']).fillna(9999)
keys=['panel','seed','e','r']
rows=[]
for key,z in x.groupby(keys):
 for t in range(1,11):
    rows.append([*key,t]+[min([9999]+list(z.budget[z[k]>=t])) for k in ['hi','lo']])
a=old.merge(pd.DataFrame(rows,columns=keys+['target','lower','upper']),on=keys+['target'],validate='1:1')
a.loc[a.feasible==0,['lower','upper']]=0
assert len(a)==6480 and a.eval('hybrid<=lower<=upper<=feasible').all()
exact=(a.lower==a.upper)&(a.upper<9999)
oldexact=(a.hybrid==a.feasible)&(a.feasible<9999)
assert sum(oldexact)==1787
print('identified',sum(exact),'old',sum(oldexact),'raised lower',sum(a.lower>a.hybrid),'lowered feasible',sum(a.upper<a.feasible))
a.replace(9999,'beyond').to_csv(out/'targets.csv',index=False)
q=x.query('budget==512').copy()
q['gain']=q.hybrid-q.lower9-q.hi+q.lo
print('positive sources',sum(q.groupby(q.panel.str.rsplit('_',n=2).str[0]).gain.sum()>0))
b=pd.read_csv('results/E543/field.csv')
for w in ['ordered','unit']:
 z=b[(b.margin==10)&(b.penalty==1)&(b.weights==w)]
 print(w,'sources with strict path benefit',sum(z.groupby(z.panel.str.rsplit('_',n=2).str[0]).strict_uniform.sum()>0))
# For two disjoint edges, mandatory endpoints cost 1 each.
for m in [1,2,5,10,100,1000,10000]:
    losses=[m,2*m];prices=[2*m,m]
    plans=list(product([0,1],repeat=2))
    def cost(plan):return 2+sum(p*b for p,b in zip(prices,plan))
    def loss(plan,i):return losses[i]*(1-plan[i])
    path=min(max(cost(t)+loss(t,i) for i,t in enumerate(z)) for z in product(plans,repeat=2))
    common=min(max(map(cost,z))+max(loss(t,i) for i,t in enumerate(z)) for z in product(plans,repeat=2))
    assert path==2+m and common==2+2*m
print('PASS',sum(exact)-sum(oldexact),'new exact grid budgets and 7 separation witnesses')
