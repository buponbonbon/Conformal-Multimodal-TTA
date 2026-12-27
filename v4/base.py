from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'v3'))
from data import *
from scipy.optimize import linprog

def residual():
    for m in (10,20):
        for name,s,y,d,obj in panels(m,True):
            old=json.loads(Path('/tmp/'+name+'277b.json').read_text())
            check(s,y,m,'recovery',old)
            assert obj['lo']<=old['lo']<=old['hi']<=obj['hi']
            live=np.flatnonzero(~blocked(m,old['proof']))
            groups=[[j for j in range(m) if int(mask)>>j&1] for mask in live if int(mask).bit_count()==old['lo']+1]
            yield name,s,y,d,old,groups
