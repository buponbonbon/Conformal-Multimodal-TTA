# RUN 415 Compare source-level mean grid differences and worst losses with purchase-first.
import pandas as pd,numpy as np,sys
from pathlib import Path
out=Path('results/E'+sys.argv[1])
rng=np.random.default_rng(415)
rows=[]
for cohort,run,n in [('primary','383',18),('transfer','391b',12)]:
    a=pd.read_csv('results/E'+run+'/blind.csv').query('budget>0')
    if run=='383':a['source']=a.panel.str.rsplit('_',n=2).str[0]
    ids=['source','seed','e','r','budget']+(['panel'] if run=='383' else [])
    b=a.pivot(index=ids,columns='arm',values='value')
    d=(b.adaptive-b['first']).rename('delta').reset_index()
    assert d.delta.notna().all() and d.source.nunique()==n
    assert d.groupby('source').size().nunique()==1
    d.to_csv(out/(cohort+'.csv'),index=False)
    for regime,g in [('all',d),*d.groupby(['e','r'])]:
        v=g.groupby('source').delta.mean().to_numpy()
        assert len(v)==n
        low,high=np.quantile(rng.choice(v,(20000,n)).mean(axis=1),[.025,.975])
        rows.append([cohort,str(regime),len(g),v.mean(),low,high,(g.delta>0).sum(),(g.delta==0).sum(),(g.delta<0).sum(),g.delta.min(),g.delta.max()])
s=pd.DataFrame(rows,columns='study regime N mean low high wins ties losses worst best'.split())
s.to_csv(out/'summary.csv',index=False)
print('PASS',len(rows),'paired summaries')
