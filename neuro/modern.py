from functools import cache
from competitors import scores
import numpy as np
def modern(T,Q,b):
    n=len(Q);X=(np.arange(len(T))[:,None]>>np.arange(n))&1
    weights=np.prod(np.where(X,Q,4-np.asarray(Q)),axis=1)
    @cache
    def node(mask,v):
        if mask==(1<<n)-1:
            return (0,int(weights[v]),0,1) if T[v] else (int(weights[v]),0,1,0)
        bit=(~mask)&(mask+1)
        return tuple(x+y for x,y in zip(node(mask|bit,v),node(mask|bit,v|bit)))
    def terminal(s):
        a,z,_,_=node(*s)
        return not a or not z or s[0].bit_count()==b
    def reward(s):
        a,z,_,_=node(*s)
        return a if not z else 0
    @cache
    def actions(s):
        m,v=s
        return [((m|h,v),(m|h,v|h)) for h in (1<<i for i in range(n)) if not m&h]
    @cache
    def policy(s,mode):
        if terminal(s):return reward(s)
        if mode in ('split','lickety'):
            vals=[sum(policy(t,'ig') for t in pair) for pair in actions(s)]
            suffix='ig' if mode=='split' else mode
        else:
            vals=[scores(node(*l),node(*r))[2 if mode=='ig' else 3] for l,r in actions(s)]
            suffix=mode
        pair=actions(s)[next(i for i,x in enumerate(vals) if x>=max(vals)-1e-8)]
        return sum(policy(t,suffix) for t in pair)
    # AO* on the partial-assignment DAG. Stale upper bounds are admissible.
    root=(0,0);upper={};closed=set();choice={}
    def bound(s):
        if s not in upper:
            if terminal(s):closed.add(s);upper[s]=reward(s)
            else:upper[s]=node(*s)[0]
        return upper[s]
    def update(s):
        val,pair=max(((sum(bound(t) for t in pair),pair) for pair in actions(s)),key=lambda z:z[0])
        upper[s]=val;choice[s]=pair
        if all(t in closed for t in pair):closed.add(s)
    bound(root)
    while root not in closed:
        path=[];s=root
        while s in choice and s not in closed:
            path.append(s)
            todo=[t for t in choice[s] if t not in closed]
            if not todo:break
            s=todo[0]
        if not path or s!=path[-1]:path.append(s)
        for v in reversed(path):update(v)
    ans=[upper[root]]+[policy(root,m) for m in ('split','lickety','asr')]
    node.cache_clear();actions.cache_clear();policy.cache_clear()
    return [v/int(weights.sum()) for v in ans]
