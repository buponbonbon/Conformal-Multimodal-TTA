# RUN 386 Independent minimax decision trees and full-action ceilings. Verify static optimum, branch costs and panel upper bounds.
import json,csv,sys,pandas as pd
from functools import lru_cache
from nested import *
from independent import bounds
sys.path.insert(0,'v3')
from data import panels
out=Path('results/E'+sys.argv[1])
gen=np.random.default_rng(382)
z=np.arange(256)[:,None]>>np.arange(8)&1
trees=[]
for trial in range(32):
    scores=gen.integers(4,size=(4,2,8));y,o=gen.integers(2,size=(2,8));c=gen.integers(1,5,size=8)
    if trial not in (10,13):continue
    e=1;r=int(trial==10);B=10 if r else 6
    def wins(a):return ((z@((a[:,None]>a).astype(int)+(a[:,None]>=a)))*(1-z)).sum(1)
    flags=np.array([50*(wins(a)-wins(b))>z.sum(1)*(8-z.sum(1)) for a,b in scores]).T
    start=tuple(np.where(o,y,-1))
    def value(x,verified):
        x=np.asarray(x);diff=(z!=x)&(x>=0)
        ok=(diff.sum(1)<=e)&(diff[:,list(verified)].sum(1)<=r)
        return int((flags[ok].min(0)==flags[ok].max(0)).sum())
    @lru_cache(None)
    def visit(x,verified,b):
        v=value(x,verified);tree={'certified':v,'left':int(b)}
        for i,t in enumerate(c):
            if t>b or i in verified or (not o[i] and x[i]>=0):continue
            nxt=[visit(x,tuple(sorted((*verified,i))),b-t)] if o[i] else [visit(x[:i]+(k,)+x[i+1:],verified,b-t) for k in [0,1]]
            w=min(a for a,_ in nxt)
            if w>v:v=w;tree={'row':i,'cost':int(t),'branches':[a for _,a in nxt]}
        return v,tree
    v,tree=visit(start,(),B)
    fixed=0
    for a in z[z@c<=B]:
        buy=(a==1)&(o==0)
        choices=np.unique(z[:,buy],axis=0) if buy.any() else [[]]
        vals=[]
        for bits in choices:
            x=np.array(start);x[buy]=bits
            vals.append(value(x,np.flatnonzero(a*o)))
        fixed=max(fixed,min(vals))
    assert v==1 and fixed==0
    trees.append(dict(trial=trial,r=r,e=e,budget=B,scores=scores.tolist(),visible=list(map(int,start)),costs=c.tolist(),tree=tree,static=fixed))
(out/'trees.json').write_text(json.dumps(trees,indent=2))
scan=compile_scan()
rows=[]
for name,_,y,d,_ in panels(10):
    for seed in [383,384,385]:
        s=np.ones(len(y),int);s[np.random.default_rng(seed).permutation(len(y))[:716]]=2
        for e in (1,5,10):
            for r in (0,1):
                l,h=scan(d,y,s,e,r)
                assert np.array_equal([l,h],bounds(d,y,s,e,r))
                rows.append([name,seed,e,r,int(((l>0)|(h<=0)).sum())])
cols=['panel','seed','e','r']
a=pd.DataFrame(rows,columns=cols+['ceiling'])
a.to_csv(out/'ceilings.csv',index=False)
x=pd.read_csv('results/E383/blind.csv').merge(a,on=cols,validate='m:1')
assert len(x)==36288 and (x.value<=x.ceiling).all()
p=x.groupby(cols+['budget']).agg({'value':'max','ceiling':'first'})
print('adaptive equal',sum((x.arm=='adaptive')&(x.value==x.ceiling)))
print('PASS two decision trees, ceiling met by at least one policy',sum(p.value==p.ceiling),'of',len(p))
