# RUN 462 Verify primary and confirmation results directly from integer counts including packages and case margins.
import math,csv
from pathlib import Path
import pandas as pd
a,b=[pd.read_csv('results/E'+k+'/cells.csv') for k in ['454','460']]
ma,mb=[pd.read_csv('results/E'+k+'/manifest.csv').query('status=="ok"') for k in ['454','460']]
assert not set(ma.hash_or_error)&set(mb.hash_or_error)
for z in (a,b):
    assert z.groupby('source').size().eq(12).all() and not z.duplicated(['source','e','r','budget']).any()
assert len(a)==444 and len(b)==468
for z,k,r in [(a,'B','first'),(a,'C','first'),(b,'test','ref')]:
    d=z[k]-z[r]
    g=d.groupby(z.source).sum()
    print(k,int((g>0).sum()),int((g==0).sum()),int((g<0).sum()),int((d>0).sum()),int((d==0).sum()),int((d<0).sum()),int(d.sum()))
n=len(g);wins=int((g>0).sum())
p=sum(math.comb(n,i)*9**(n-i) for i in range(wins,n+1))/10**n
assert n==39 and wins==18 and abs(p-7.76461168397259e-9)<1e-18
print('PASS 912 cases, disjoint file hashes and exact confirmation tail',p)
