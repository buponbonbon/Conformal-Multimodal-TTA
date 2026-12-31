# RUN 469 Verify central claims in all five questions from archived rows and rerun arithmetic.
from pathlib import Path
import pandas as pd,numpy as np,runpy
def read(id,file):
    return pd.read_csv(f'results/E{id}/{file}.csv')
x=read(430,'comparison')
print([(c,sum(x.lower9==x[c])) for c in x.columns[6:]])
assert len(x)==3888 and (x.hybrid>=x.lower9).all() and sum(x.hybrid==x.lower9)==2175
assert sum(x.lower9==x.upper9)==2089 and sum((x.lower9==x.hybrid)&(x.lower9!=x.upper9)&(x.lower9>0))==86
print('RQ1 2089 to 2175')
runpy.run_path('review/audit18.py')
x=read(466,'cells')
assert len(x)==2808 and min(x.tree-x.base)>=0
a=read(400,'corrections')
assert a.iloc[:,3:].sum().tolist()==[52224,26112,11344,656] and not a.loc[a.r!=0,'reversed'].sum()
z=read(405,'replan')
assert (len(z),sum(z.new<z.old),sum(z.new>z.old))==(1776,548,435)
t=read(403,'latency')
print('RQ3',len(t),t.iloc[:,3:].quantile([.5,.95]).values.tolist())
x=read(436,'cells')
assert len(x)==264 and sum(x.individual>x.full)==228 and (x.individual-x.full).sum()==1726 and min(x.full-x.feasible)>=0
x=read(442,'cells')
x['d']=x.individual-x.full
print(x.groupby('arm').d.mean())
assert min(x.full-x.feasible)>=0
w=x.pivot(index=['source','e','r','budget'],columns='arm',values='d')
assert len(w)==800 and (w.gt(0).sum()==699).all() and (w.gt(0).sum(axis=1)==1).sum()==64
assert np.allclose(w.mean().round(2),[6.96,6.14])
print('PASS five RQs, archived counts only. RQ3 service checks remain historical.')
