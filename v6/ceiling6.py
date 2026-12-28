# RUN 366 Recompute paired differences, full visibility ceilings and table-level wins using E365b record. No exclusion of null effects.
import csv,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
base=Path('results/E365b')
out=Path('results/E'+sys.argv[1])
curves=defaultdict(dict)
for row in csv.DictReader((base/'tables.csv').open()):
    key=(row['source'],int(row['e']))
    b=int(row['budget'])
    assert b not in curves[key]
    curves[key][b]=(int(row['nominal']),int(row['adjusted']))
assert len(curves)==60
with (out/'paired.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['table','errors','nominal','adjusted','difference','full_count'])
    for e in (1,2,4):
        deltas=[];ceilings=[];tot=np.zeros(2,int)
        for (name,r),curve in curves.items():
            if r!=e:continue
            assert sorted(curve)==list(range(0,65,2))
            a=np.array([curve[b] for b in sorted(curve)])
            assert np.all(np.diff(a,axis=0)>=0) and a[-1,0]==a[-1,1]<=4
            x,y=a.sum(0)
            w.writerow([name,r,x,y,y-x,a[-1,0]])
            deltas.append(y-x);ceilings.append(a[-1,0]);tot+=a.sum(0)
        d=np.array(deltas)
        assert len(d)==20
        ci=np.percentile(np.random.default_rng(365).choice(d,(10000,20)).mean(1),[2.5,97.5])
        print(e,'sums',*tot,'diff',sum(d),'CI',ci.tolist(),'W/T/L',sum(d>0),sum(d==0),sum(d<0),'full',sum(ceilings),'null tables',ceilings.count(0))
print('PASS checked 1980 paired cells, 60 table-radius records')
