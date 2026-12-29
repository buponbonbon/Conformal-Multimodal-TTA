# RUN 425 Reconcile joint results against original inverse queries and all endpoint counts.
import pandas as pd,sys
from pathlib import Path
out=Path('results/E'+sys.argv[1])
keys=['panel','seed','e','r']
a=pd.read_csv('results/E420/joint.csv')
z=pd.read_csv('results/E392b/bounds.csv').query('budget==0').assign(joint=lambda t:t.upper9)
g=pd.concat([z,a]).sort_values(keys+['budget']).groupby(keys)
rows=[]
for key,t in g:
    assert len(t)==7 and t.joint.is_monotonic_increasing
    for target in range(1,11):
        ok=t[t.joint>=target]
        rows.append([*key,target,int(ok.budget.min()) if len(ok) else 9999])
b=pd.read_csv('results/E414/targets.csv').replace('beyond',9999)
b=b.merge(pd.DataFrame(rows,columns=keys+['target','joint']),on=keys+['target'],validate='one_to_one')
assert len(b)==6480 and ((b.reserve.astype(int)<=b.joint)&(b.joint<=b.feasible.astype(int))).all()
b.replace(9999,'beyond').to_csv(out/'inverse.csv',index=False)
new=b.reserve.astype(int)<b.joint
print('raised',new.sum(),'new exact',(new&(b.joint==b.feasible.astype(int))&(b.joint<9999)).sum())
print('sum gap',sum(a.upper9-a.lower9),sum(a.joint-a.lower9),'exact',sum(a.joint==a.lower9),'positive',sum((a.joint==a.lower9)&(a.lower9>0)))
assert sum(a.joint==a.lower9)==2155
print('PASS 6480 queries and 3888 endpoints')
