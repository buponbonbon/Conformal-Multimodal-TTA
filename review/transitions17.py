# RUN 449 Tabulate paired changes to distinguish equal margins from equal decisions. Check anonymity and held-out source reuse by exact hash.
import pandas as pd,sys
from pathlib import Path
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E442/cells.csv')
a=x.assign(strict=x.individual>x.full).pivot(index=['source','e','r','budget'],columns='arm',values='strict')
b=pd.crosstab(a.random,a.selective)
assert b.values.sum()==800 and b.loc[True].sum()==699 and b[True].sum()==699
b.to_csv(out/'transition.csv')
old=''.join(Path('results/E'+k+'/log.txt').read_text() for k in ['391b','422','436'])
m=pd.read_csv('results/E442/manifest.csv').query('status=="ok"')
assert len(m)==100 and not any(k in old for k in m.hash_or_error)
print('PASS no matching raw hashes in three prior logs. Both, random-only, selective-only, neither',*b.values[::-1,::-1].flatten())
