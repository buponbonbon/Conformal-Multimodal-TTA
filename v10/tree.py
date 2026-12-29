# RUN 401 Union budget bound. Independent backwards recursion, all grid budgets plus two strict V8 trees.
from common10 import *
sys.path.insert(0,'v8')
from exact import minimax
from functools import lru_cache
import json
def model(F,o,y,c,e,r):
    O=int(o@bits);X=int((o*y)@bits)
    fees=Z@c
    @lru_cache(None)
    def state(a,x):
        ok=(pop[(ids^x)&(a|O)]<=e)&(pop[(ids^x)&a&O]<=r)
        f=F[ok]>0
        v=int((f==f[0]).all(0).sum())
        probs=f.mean(0)
        h=sum(-t@np.log2(t.clip(1e-14)) for t in (probs,1-probs))
        return v,h
    def actions(a,x,b):
        for j,t in enumerate(c):
            bit=1<<j
            if a&bit or t>b:continue
            yield t,[(a|bit,z,b-t) for z in ([x] if O&bit else [x,x|bit])]
    @lru_cache(None)
    def opt(a,x,b):
        best=state(a,x)[0],a
        for t,ch in actions(a,x,b):
            branches=[opt(*z) for z in ch]
            v=min(k for k,u in branches);u=int(np.bitwise_or.reduce([u for k,u in branches]))
            if (v,-fees[u])>(best[0],-fees[best[1]]):best=v,u
        return best
    return X,state,actions,opt
def test(i,F,o,y,c,e,r,only=None):
    X,state,actions,opt=model(F,o,y,c,e,r)
    fixed,adaptive,fees=minimax(F>0,int(o@bits),X,c,e,r)
    for b in range(len(fixed)) if only is None else [only]:
        v,u=opt(0,X,b)
        assert fixed[b]<=v==adaptive[b] and fixed[fees[u]]>=v
        if only is not None:assert fixed[b]==0 and v==1
        yield i,e,r,b,fixed[b],v,fees[u]
if __name__=='__main__':
    rows=[z for i,d,y,o,c,F in panels() for e in (1,2) for r in (0,1) for z in test(i,F,o,y,c,e,r)]
    for t in json.load(open('results/E386/trees.json')):
        R=2*rankdata(t['scores'],axis=2);x=np.array(t['visible'])
        F=50*Z@(R[:,0]-R[:,1]).T-(pop*(8-pop))[:,None]
        rows.extend(test('old'+str(t['trial']),F,(x>=0).astype(int),x.clip(0),np.array(t['costs']),1,t['r'],t['budget']))
    save('union','trial e r budget static adaptive union_cost',rows)
    print('PASS',len(rows)-2,'new cells, strict gains',sum(t[5]>t[4] for t in rows[:-2]),'and both prior examples')
