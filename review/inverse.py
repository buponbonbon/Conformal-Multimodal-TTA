# RUN 414 Test inverse target brackets and isolate nonzero reserve closures.
import pandas as pd,sys
from pathlib import Path
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E392b/bounds.csv')
x['source']=x.panel.str.rsplit('_',n=2).str[0]
a=x.query('budget>0').copy()
a['tight']=a.upper9<a.upper
a['gain']=a.upper-a.upper9
for key in ['value','lower9']:
    a[key+'New']=a.tight&(a[key]==a.upper9)
    a[key+'Pos']=a[key+'New']&(a[key]>0)
cols=['tight','gain','valueNew','valuePos','lower9New','lower9Pos']
assert len(a)==3888 and a.gain.min()>=0
for key in ['source','budget','e']:
    a.groupby(key)[cols].sum().to_csv(out/(key+'.csv'))
print(a[cols].sum(),a.groupby('e')[cols].sum(),(a.groupby('source')[cols].sum()>0).sum())
rows=[]
for idx,g in x.groupby(['panel','seed','e','r']):
    g=g.sort_values('budget')
    assert len(g)==g.budget.nunique()==7 and g.ceiling.nunique()==1
    for t in range(1,11):
        def hit(col):
            ok=g.budget[g[col]>=t]
            return int(ok.min()) if len(ok) else 9999
        s,u,l=map(hit,['upper','upper9','lower9'])
        assert s<=u<=l
        rows.append([*idx,t,t>g.ceiling.iloc[0],s,u,l])
b=pd.DataFrame(rows,columns='panel seed e r target impossible split reserve feasible'.split())
assert len(b)==6480 and (b.loc[b.impossible,'split']==9999).all()
b.replace(9999,'beyond').to_csv(out/'targets.csv',index=False)
c=b[~b.impossible]
exact=(c.reserve==c.feasible)&(c.feasible<9999)
open_= (c.reserve<c.feasible)&(c.feasible<9999)
print('impossible exact open censored improved newExact ruledOutGrid',b.impossible.sum(),exact.sum(),open_.sum(),(c.feasible==9999).sum(),(c.reserve>c.split).sum(),(exact&(c.reserve>c.split)).sum(),(c.reserve==9999).sum())
assert sum([b.impossible.sum(),exact.sum(),open_.sum(),(c.feasible==9999).sum()])==6480
print('PASS 6480 target brackets')
