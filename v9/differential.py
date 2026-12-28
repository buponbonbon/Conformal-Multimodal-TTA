# RUN 393 Direct JS vs Python, all nested and minimax curves. Zero differences and reject all altered reports.
import json
from planner import *
import subprocess
rng=np.random.default_rng(393)
cases=[]
for i in range(120):
    n=2+i%11
    cases.append(dict(labels=rng.integers(2,size=n).tolist(),known=rng.integers(2,size=n).tolist(),cost=rng.integers(1,21,size=n).tolist(),pairs=rng.integers(-3,4,(1+i%10,2,n)).tolist(),errors=i%(n+1),reviewErrors=min(i%2,i%(n+1))))
js="""const solve=require('./v9/check.js');console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')).map(solve)))"""
res=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(cases),text=True))
assert len(res)==120
count=0
for p,curve in zip(cases,res):
    obj=dict(input=p,frontier=curve)
    verify(obj)
    count+=len(curve['joint'])*len(curve)
    curve['joint'][0][0]+=1
    try:verify(obj)
    except ValueError:pass
    else:raise AssertionError
print('PASS 120 complete frontiers',count,'cells and 120 rejected mutations')
