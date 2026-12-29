# RUN 408 Exploratory closure decomposition and paired sensitivity. No threshold changes.
import pandas as pd,numpy as np,sys
from pathlib import Path
from scipy.stats import binomtest
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E392b/bounds.csv').query('budget>0').copy()
assert len(x)==3888 and x.eval('0<=value<=lower9<=upper9<=upper<=ceiling').all()
x['source']=x.panel.str.rsplit('_',n=2).str[0]
g=x.groupby(['panel','seed','e','r'])
assert (g[['lower9','upper9']].diff().fillna(0)>=0).all().all()
x['gap']=x.upper9-x.lower9
x['exact']=x.gap==0
x['zero']=x.exact&(x.lower9==0)
x['stop']=x.lower9==x.ceiling
x['window']=x.lower9==g.upper9.shift(-1)
x['windowonly']=x.window&~x.stop
x['base']=x.value==x.upper
x['reserve']=x.value==x.upper9
x['offline']=x.lower9==x.upper
x['plain']=x.value==x.ceiling
for col in ['source','budget',['e','r']]:
    t=x.groupby(col)[['plain','base','reserve','offline','exact','zero','stop','windowonly','gap']].sum()
    t.to_csv(out/((col if type(col)==str else 'errors')+'.csv'))
print(t.sum().to_dict(),x.gap.value_counts().to_dict())
print(pd.read_csv(out/'budget.csv').to_string(index=False))
rows=[]
for study,file in [('main','383'),('transfer','391b')]:
    a=pd.read_csv('results/E'+file+'/blind.csv')
    if study=='main':a['source']=a.panel.str.rsplit('_',n=2).str[0]
    for (e,r),h in a.groupby(['e','r']):
        p=h.groupby(['source','arm']).value.sum().unstack()
        d=p.adaptive-p['first'];n=len(d);scale=6 if study=='main' else 3
        w=int((d>0).sum());l=int((d<0).sum())
        loo=(d.sum()-d)/((n-1)*scale)
        rows.append([study,e,r,w,n-w-l,l,loo.min(),loo.max(),binomtest(w,w+l).pvalue if w+l else 1])
s=pd.DataFrame(rows,columns='study e r W T L min max signP'.split())
s.to_csv(out/'sensitivity.csv',index=False)
print(s.round(4).to_string(index=False))
print('PASS 3888 positive cells, 10 source deletion analyses')
