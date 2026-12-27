from pathlib import Path
import json,sys,hashlib,csv
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'budgetlab'))
from portfolio import contrasts,verdict
from checkproof import check
from envelope import sandwich
GRID=sorted([*range(0,1025,16),716])

def panels(m,hard=False):
    for row in (ROOT/'results/E244/fit.txt').read_text().splitlines():
        key,*_,expected=row.split()
        with np.load('/tmp/scores244/'+key+'.npz') as data:
            s,y=data['S'],data['y']
        assert hashlib.sha256(s.tobytes()+y.tobytes()).hexdigest()==expected
        for split in (0,1):
            name=key+'_'+str(split)+'_'+str(m)
            obj=json.loads((ROOT/f'results/E245/{name}.json').read_text())
            if hard and obj['lo']==obj['hi']:continue
            sl=slice(split*1024,split*1024+1024)
            scores=s[:,sl]
            d=contrasts(scores,[(i,(i+1)%20) for i in range(0,20,20//m)])
            yield name,scores,y[sl],d,obj

def blocked(m,proof):
    dead=np.zeros(1<<m,dtype=bool)
    for J,w in proof:
        dead[sum(1<<i for i in J)]=True
    for i in range(m):
        z=dead.reshape(-1,2,1<<i)
        z[:,1]|=z[:,0]
    return dead
