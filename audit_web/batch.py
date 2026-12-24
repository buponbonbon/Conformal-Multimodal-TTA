from check import HASH,load
from pathlib import Path
from scipy.stats import rankdata
import numpy as np
import json,subprocess,csv
HASH['Soh']='aa594d87fc23cb0bb4673869225e566c3009b36d41ad8185443a781d27cd32b6'
out=Path('results/E027')
out.mkdir()
rng=np.random.default_rng(2701)
def test(d,brute):
    a,b=[rankdata(d[g],axis=1).mean(0) for g in ('A','B')]
    rank=np.argsort(-abs(a-b),kind='stable')[:2].tolist()
    result=json.loads(subprocess.check_output(['node','audit_web/batch.js'],input=json.dumps([d,rank,brute]).encode()))
    if brute: assert result[-1]<=1e-10
    assert result[1]<=min(result[2:4])+1e-10
    return result
with (out/'pairs.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('dataset initial optimum rank greedy extra_fraction nodes brute_error'.split())
    for i in range(30):
        d={g:rng.integers(1,6,(3,8)).tolist() for g in ('A','B')}
        d.update(y=[0,1]*4,paired=bool(i%2))
        w.writerow([i,*test(d,True)])
    for name in HASH:
        w.writerow([name,*test(load(name)[0],False)])
        f.flush()
