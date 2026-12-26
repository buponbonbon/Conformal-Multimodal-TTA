from policy import *
from competitors import Tree,external
import time
src=Path('neuro/policy.py').read_text()
def measure(tree,b,fast):
    tree.clear()
    start=time.perf_counter_ns()
    seq=tree.prefix() if fast else None
    a,node,n=tree.plan(b,'DP',seq)
    return a,node,n,(time.perf_counter_ns()-start)/1e6
def run(T,P,j):
    tree=Tree(T,P)
    prior='fair' if P is None else 'score'
    raw,fast=(True,False) if j%2 else (False,True)
    times={v:measure(tree,5,v) for v in [raw,fast]}
    assert times[True][0]==times[False][0]
    seq=tree.prefix()
    nodes={m:tree.plan(8,m)[1] for m in external+['mean','minimax']}
    if tree.fair:assert len(set(nodes[m] for m in external))==1
    for b in range(9):
        a,node,_=tree.plan(b,'DP',seq)
        f,ids=tree.fixed(b)
        assert a>=f
        if seq is not None:assert a==f==tree.mass(nodes['EC2'],b)
        fixed=tree.plan(b,'DP',ids)
        assert fixed[0]==f
        for method,root in [('screenDP',node),('fixed',fixed[1]),*nodes.items()]:
            val=tree.mass(root,b)
            assert val<=a
            if method=='screenDP':assert val==a
            stop,k=tree.play(root,j,b)
            yield [b,method,val/tree.total,stop,k,int(seq is not None),times[True][2],times[False][2],times[True][3],times[False][3]]
    tree.clear()
with (out/'cases.csv').open('w') as file,(out/'panels.csv').open('w') as panels:
 w=csv.writer(file,lineterminator='\n');v=csv.writer(panels,lineterminator='\n')
 head=['seed','name','rival','cap']
 w.writerow(head+'law budget method prob stop labels ordered fastStates dpStates fastMS dpMS'.split())
 v.writerow(head+['status'])
 for seed in range(15301,15307):
    exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
    for name,scores,Z,y,orders in tables(False):
        hidden=[int(np.where(Z[0]!=Z[1<<i])[0][0]) for i in range(N)]
        j=sum(int(x)<<i for i,x in enumerate(y))
        for i in [1,2]:
            if min(scores[0].max(),scores[i].max())<.5:
                for r in caps:v.writerow([seed,name,i,r,'invalid'])
                continue
            q=np.rint(2*(scores[0]+scores[i])[hidden]).clip(1,3).astype(int)
            for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                status='open' if T.any() and not T.all() else 'terminal'
                v.writerow([seed,name,i,r,status])
                if status=='open':
                    for tag,P in [('fair',[2]*N),('score',q)]:
                        for row in run(T,P,j):w.writerow([seed,name,i,r,tag]+row)
        file.flush();panels.flush()
        print(seed,name,flush=True)
