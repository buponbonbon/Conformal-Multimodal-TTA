# RUN 591 Reconcile source counts, cost denominators and break-even coordination charges.
from pathlib import Path
import pandas as pd,numpy as np
r=Path('results')
a=pd.read_csv(r/'E588/rescue.csv')
f=a.fixed<np.inf;v=a.adaptive<np.inf
assert len(a)==3060 and (a.fixed>=a.adaptive).all()
assert ((a.live==0).sum(),(~v).sum(),(~f&v).sum(),(f&(a.live>0)).sum())==(716,2032,34,278)
assert a[~f&v].panel.str.rsplit('_',n=2).str[0].nunique()==14
x=pd.read_csv(r/'E568/external.csv').query('k==2')
assert (x.fixed>=x.worst).all() and (x.worst>=x.realized).all()
for k,z in x.groupby('source'):
 print(k,len(z),'sums',z[['fixed','worst','realized']].sum().tolist(),'strict',sum(z.worst<z.fixed),sum(z.realized<z.fixed),'empty',sum(z.stable==0))
 print('percent',100*(1-z.worst.sum()/z.fixed.sum()),100*(1-z.realized.sum()/z.fixed.sum()),'overhead per block seconds',(z.fixed-z.realized).mean()/1e6,'median saving',(z.fixed-z.realized).median()/1e6)
print('PASS 3060 ensemble blocks and 386 primary time blocks')
