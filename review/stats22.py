# RUN 491 Reconstruct every paired contrast from integer rows with whole-task uncertainty.
import numpy as np,pandas as pd,sys,itertools
from pathlib import Path
d=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E490b/controls.csv')
old=pd.read_csv('results/E481b/cells.csv')
keys=['source','e','r','budget','bp']
roster=set(map(tuple,old[keys].values))
spec=[(k,2201) for k in ['BALD','perprice','Core','BADGE','Entropy']]+list(itertools.product(['BADGE','Entropy'],[2202,2203]))
assert len(x)==3996 and len(roster)==444 and (x.guarded>=x.plain).all()
draw=np.random.default_rng(491).integers(37,size=(20000,37))
rows=[]
for k,seed in spec:
    a=x[(x.seed==seed)&(x.method==k)]
    assert len(a)==444 and set(map(tuple,a[keys].values))==roster
    for mode in ['plain','guarded']:
        delta=a.bp-a[mode]
        g=delta.groupby(a.source).mean()
        lo,hi=np.quantile(g.to_numpy()[draw].mean(axis=1),[.025,.975])
        rows.append([k,seed,mode,a[mode].sum(),sum(delta>0),sum(delta==0),sum(delta<0),delta.sum(),delta.min(),sum(g>0),sum(g==0),sum(g<0),lo,hi,sum(a.guarded>a.plain)])
t=pd.DataFrame(rows,columns='method seed mode total w t l net worst tw tt tl low high switches_improving'.split())
t.to_csv(d/'summary.csv',index=False)
print(t.round(4).to_csv(index=False).strip())
assert (t.w+t.t+t.l==444).all() and (t.tw+t.tt+t.tl==37).all() and (t.net+t.total==880).all()
print('PASS 18 paired summaries, 37 whole tasks, all seeds retained')
