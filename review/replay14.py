# RUN 437 Rerun RQ6 with hash comparison and independently verify each fractional capacity.
import runpy,sys,contextlib,io
from pathlib import Path
import count13 as method
import numpy as np
checks=0
def verify(a,t,c,w,B,cost):
    global checks
    q=10**9
    # Independent upward rounding and integer dual price via expanded unit prices
    v=np.zeros(len(c),dtype=np.int64)
    for row,need,k in zip(a,t,w):
        v+=k*(-((-q*row)//need))
    density=[60*int(z)//int(p) for z,p in zip(v,c)]
    units=sorted((z for z,p in zip(density,c) for _ in range(int(p))),reverse=True)
    price=units[B] if B<len(units) else 0
    dual=B*price+sum(max(0,60*int(z)-price*int(p)) for z,p in zip(v,c))
    assert dual==cost
    checks+=1
base=method.count13
def audited(data,m,b):
    return base(data,m,b,verify)
method.count13=audited
out=Path('results/E'+sys.argv[1])
with contextlib.redirect_stdout(io.StringIO()) as buf:
    runpy.run_path('review/hold14.py')
old=Path('results/E436')
def hashes(s):
    return sorted(x for x in s.splitlines() if len(x.split())==2 and len(x.split()[1])==64)
assert hashes(buf.getvalue())==hashes((old/'log.txt').read_text())
for key in ['cells.csv','sources.csv']:
    assert (out/key).read_bytes()==(old/key).read_bytes()
import csv
rows=list(csv.DictReader((out/'cells.csv').open()))
for b in [32,64,128,192]:
    z=[r for r in rows if int(r['budget'])==b]
    gain=[int(r['individual'])-int(r['full']) for r in z]
    print(b,len(z),sum(v>0 for v in gain),sum(gain),min(gain),max(gain))
print('PASS',checks,'dual checks and matching rerun',len(rows),'cells')
