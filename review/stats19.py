# RUN 467 Package-weighted paired analysis and performance limits.
import pandas as pd,numpy as np,sys,itertools
from pathlib import Path
o=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E466/cells.csv')
keys=list(x.columns[:6])
assert set(map(tuple,x[keys].values))==set((s,t,p,e,r,b) for s,t,p,(e,r),b in itertools.product(pd.read_csv('results/E460/manifest.csv').query("status=='ok'").source,[1901,1902],['mix','cheap','expensive'],[(1,0),(3,1),(5,0)],[64,128,192,256])) and len(x)==2808
x['pkg']=x.source.str.split('/').str[0]
x['d']=x.tree-x.base
assert (x.d>=0).all() and (x.base>=x.pf).all() and (x.tree<=10).all()
for k in ['price','seed','budget','e','source','pkg',['price','budget']]:
    t=x.groupby(k).d.agg(['size','sum','mean','min','max',lambda a:sum(a>0)])
    t.columns=['n','total','mean','worst','best','wins']
    t.to_csv(o/(str(k if isinstance(k,str) else 'grid')+'.csv'))
    if k not in ['source','pkg']:print(t.to_string())
g=x.groupby('pkg').d.mean()
ci=np.quantile(np.random.default_rng(467).choice(g,(20000,len(g))).mean(1),[.025,.975])
l=(g.sum()-g)/(len(g)-1)
nt=sum(x.groupby('source').d.sum()>0)
ratio=(x.tree_ms/x.base_ms).median()
print('cases',sum(x.d>0),sum(x.d==0),sum(x.d<0),'gain',x.d.sum(),'tasks',nt,'packages',sum(g>0),'balanced',g.mean(),'CI',*ci,'LOO',l.min(),l.max())
print('time',x.base_ms.median(),x.tree_ms.median(),'median paired ratio',ratio,'ratio of medians',x.tree_ms.median()/x.base_ms.median())
adopt=nt>=10 and g.mean()>=.02 and (x.groupby('seed').d.sum()>0).all() and (x.groupby('price').d.sum()>0).sum()>=2
print('PASS arithmetic, adoption',bool(adopt),'time gate',ratio<=2,'deployment',bool(adopt and ratio<=2))
