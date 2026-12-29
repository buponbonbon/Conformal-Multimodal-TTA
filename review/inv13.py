# RUN 432 Compare inverse targets with frozen V12 values, enforce nested brackets.
from pathlib import Path
import sys,pandas as pd
out=Path('results/E'+sys.argv[1])
keys=['panel','seed','e','r']
x=pd.read_csv('results/E430/comparison.csv')
z=pd.read_csv('results/E392b/bounds.csv').query('budget==0').assign(hybrid=lambda t:t.upper9)
rows=[]
for key,g in pd.concat([z,x]).sort_values(keys+['budget']).groupby(keys):
    assert len(g)==7 and g.hybrid.is_monotonic_increasing
    for t in range(1,11):
        b=g.budget[g.hybrid>=t]
        rows.append([*key,t,9999 if b.empty else b.min()])
a=pd.read_csv('results/E425/inverse.csv').replace('beyond',9999)
a=a.merge(pd.DataFrame(rows,columns=keys+['target','hybrid']),on=keys+['target'],validate='one_to_one')
assert len(a)==6480 and ((a.joint.astype(int)<=a.hybrid)&(a.hybrid<=a.feasible.astype(int))).all()
exact=(a.hybrid==a.feasible.astype(int))&(a.hybrid<9999)
new=a.hybrid>a.joint.astype(int)
a.replace(9999,'beyond').to_csv(out/'targets.csv',index=False)
print('PASS',sum(new),'raised',sum(new&exact),'new exact',sum(exact),'total')
