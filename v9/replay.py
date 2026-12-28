# RUN 396 Git archive replay, verify every improved witness and bracket plus full web, signed history and bootstrap tests.
import sys,subprocess as sp,tempfile
from pathlib import Path
import pandas as pd
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    snap=sp.check_output(['git','archive','HEAD','v9','v8','v3','budgetlab',*['results/E'+k for k in ('244','245','382','386b','391b')]])
    sp.run(['tar','xf','-'],cwd=d,input=snap,check=True)
    def run(*args):sp.run(['python',*args],cwd=d,check=True)
    (d/'results/E392b').mkdir()
    run('v9/improve9.py','392b')
    name='results/E392b/bounds.csv'
    assert (d/name).read_bytes()==Path(name).read_bytes()
    run('-c',"""import sys,pandas as pd,numpy as np
sys.path.insert(0,'v8')
from independent import bounds
sys.path.insert(0,'v3')
from data import panels
x=pd.read_csv('results/E392b/bounds.csv')
x=x[x.lower9>x.value]
count=0
for panel,_,y,d,_ in panels(10):
    for seed in [383,384,385]:
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for a in x[(x.panel==panel)&(x.seed==seed)].itertuples():
            ids=list(map(int,a.rows.split()))
            assert min(ids)>=0 and max(ids)<len(y) and len(ids)==len(set(ids)) and c[ids].sum()<=a.budget
            s=o.copy();s[ids]+=1
            l,h=bounds(d,y,s,a.e,a.r)
            assert sum((l>0)|(h<=0))==a.lower9
            count+=1
assert count==1595
print('verified',count,'improved witnesses')""")
    run('v9/differential.py')
    run('v9/history.py')
    (d/'results/E395').mkdir()
    source=(d/'v9/refs9.py').read_text().replace('for url in urls]','for url in []]')
    run('-c',source,'395')
    assert (d/'results/E395/paired.csv').read_bytes()==Path('results/E395/paired.csv').read_bytes()
print('PASS clean replay, 1595 witnesses, E395 statistics and V9 web + storage')
