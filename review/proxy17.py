# RUN 446 Evaluate published effort ratios as cross-domain proxies, with independent extrema checks.
from joint12 import *
from independent import bounds
import blind,pandas as pd
from pathlib import Path
blind.scan=scan
blind.budgets=[130*v for v in [64,128,192,256]]
out=Path('results/E'+sys.argv[1])
rows=[]
for name,_,y,d,_ in panels(10):
    rng=np.random.default_rng(383)
    o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
    for price in [130,8,12]:
        c=np.where(o,price,130)
        for e,r in [(1,0),(10,1)]:
            for arm in ['adaptive','first']:
                path=blind.path(arm,d,y,o,c,e,r,None)
                for b in blind.budgets:
                    ids=path[c[path].cumsum()<=b]
                    s=o.copy();s[ids]+=1
                    assert len(set(ids))==len(ids) and c[ids].sum()<=b
                    l,h=scan(d,y,s,e,r)
                    assert np.array_equal([l,h],bounds(d,y,s,e,r))
                    rows.append([name,price,e,r,arm,b,((l>0)|(h<=0)).sum()])
a=pd.DataFrame(rows,columns='panel review e r arm budget count'.split())
a.to_csv(out/'proxy.csv',index=False)
a['source']=a.panel.str.rsplit('_',n=2).str[0]
for k,z in a.groupby(['review','e','r']):
    g=z.groupby(['source','arm'])['count'].sum().unstack()/2
    v=g.adaptive-g['first']
    print(*k,round(v.mean(),4),sum(v>0),sum(v==0),sum(v<0))
assert len(a)==1728
print('PASS 1728 checked endpoints. Field gate HOLD.')
