# RUN 484 Independent aggregate checks and first target crossing accounting.
import pandas as pd,numpy as np,sys
from pathlib import Path
x=pd.read_csv('results/E481b/cells.csv')
m=pd.read_csv('results/E481b/manifest.csv')
assert len(x)==444 and x.source.nunique()==37 and m.hash.is_unique and not x.duplicated(['source','e','budget']).any()
assert (x.bp>=x.pf).all() and (x.identity>=x.pf).all()
for name in ['bp','identity','anytime']:
    v=x[name]-x.pf
    print(name,'WTL',sum(v>0),sum(v==0),sum(v<0),'delta',sum(v),'tasks',sum(v.groupby(x.source).sum()>0),'sum',sum(x[name]))
print('lost',x.lost.sum(),'time ratios', (x.bp_ms/x.pf_ms).median(),(x.id_ms/x.pf_ms).median())
rows=[]
for (n,e),z in x.groupby(['source','e']):
    z=z.sort_values('budget')
    assert z.initial.nunique()==1 and z.anytime.is_monotonic_increasing
    for t in range(1,11):
        def first(k):
            return next((b for b,v in zip(z.budget,z[k]) if v>=t),None)
        rows.append([n,e,t,t<=z.initial.iloc[0],first('pf'),first('bp')])
a=pd.DataFrame(rows,columns='task e target initial pf bp'.split())
a.to_csv(Path('results/E'+sys.argv[1])/'targets.csv',index=False)
p=a[~a.initial]
z=p.dropna()
v=1-z.bp/z.pf
print('initial',a.initial.sum(),'neither',sum(p.bp.isna()),'only bp',sum(p.pf.isna()&p.bp.notna()),'paired',len(z),'strict',sum(v>0),'ties',sum(v==0),'median',v.median(),'mean',v.mean())
assert (v>=0).all() and len(a)==1110
g=pd.read_csv('results/E482/game.csv')
assert (g.optimum>=g.guard).all() and (g.guard>=g.pf).all()
print('positive exact',sum(g.optimum>0),sum((g.optimum==g.guard)&(g.guard>0)))
print('PASS accounting. Efficiency', (x.bp_ms/x.pf_ms).median()<=2,'savings',v.median()>=.05,'anytime',x.anytime.sum()>=x.bp.sum())
