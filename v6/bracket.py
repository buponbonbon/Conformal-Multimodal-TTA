# RUN 350 Retry unresolved three B panels. Bracket unresolved budgets from both sides. Record full signs and residual ranges.
from live import *
import tempfile,enhance
from audit import validate
from math import ceil
def threshold(d,y):
    G,H,h=sandwich(d,y,0)
    lp=linprog(-np.ones(1024),A_ub=G,b_ub=h,bounds=(0,1))
    guess=max(0,min(1024,ceil(1024+lp.fun))) if lp.success else 512
    low=-1;high=1024;exclude=None;rows=list(range(1024))
    seen=set()
    for _ in range(32):
        if low+1==high:break
        b=guess if low<guess<high and guess not in seen else (low+high)//2
        if b in seen:
            available=[j for j in range(low+1,high) if j not in seen]
            if not available:break
            b=min(available,key=lambda j:abs(b-j))
        seen.add(b)
        ans=enhance.search(d,y,b,True)
        if not ans:
            guess=b+1;continue
        how,v=ans
        validate(d,y,b,how,v)
        if how=='rows':
            high=b;rows=v;guess=b-1
        else:
            low=b;exclude=v;guess=b+1
    return [low+1,high,exclude,rows]
out=Path('results/E'+sys.argv[1])
exact=0;conflicts=0;adj=0
with tempfile.TemporaryDirectory() as tmp,open(out/'proof.jsonl','w') as f:
    enhance.hunt=enhance.setup(tmp)
    for name,s,y,d,o in panels(10):
        if name not in ['Higgs_0_10','eye_movements_1_10','jannis_1_10']:continue
        print(name,verdict(d[:2],y).tolist())
        p=[threshold(d[J],y) for J in [[0],[1],[0,1]]]
        adj+=sum(a==b for a,b,_,_ in p)
        left=max(p[0][1],p[1][1])
        last=p[2][0]-1
        full=all(a==b for a,b,_,_ in p)
        exact+=full
        if left<=last:
            conflicts+=1
            print(json.dumps([name,left,last,full,p]),file=f)
        print(name,[(a,b) for a,b,_,_ in p],left,last)
print('certified nonempty intervals',conflicts,'complete threshold triples',exact,'exact thresholds',adj,'of 9')
