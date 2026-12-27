import pandas as pd, numpy as np,sys
from scipy.stats import binomtest
d=pd.read_csv('results/E167/bench.csv')
a=d.query('status==7').pivot(index=['name','k'],columns='method',values='ms')
v=np.log(a['all']/a.search).groupby(level=0).mean()
ci=np.quantile(np.exp(np.random.default_rng(16401).choice(v,(10000,len(v))).mean(1)),[.025,.975])
print('sources',len(v),'speed',np.exp(v.mean()),ci,'sign',binomtest(int((v>0).sum()),int((v!=0).sum())))
print(d.query("method=='search' and status==7").groupby('k').quarters.agg(['count',lambda x:(x>0).sum()]))
print(d.query("k==128").groupby('method')[['calls','ms']].median())
