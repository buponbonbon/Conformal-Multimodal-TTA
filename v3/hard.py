# RUN 275 Recheck 72 baseline packets, enumerate eight unresolved intervals.
# RUN 276 Count live coalitions at the first cardinality above the verified lower bound.
# RUN 277 Try LP separation or rounded primal for up to 24 live groups per panel. Check every emitted integer certificate and row set.
from data import *
from scipy.optimize import linprog
from scipy.stats import rankdata
from time import monotonic

def improve(d,y,obj,groups):
    G,H,_=sandwich(d,y,716)
    proof=list(obj['proof'])
    lo=obj['lo']
    rows=obj['rows']
    separated=0
    for mask in groups[:24]:
        J=[i for i in range(len(d)) if int(mask)>>i&1]
        A=G[J]
        scale=np.maximum(A.sum(1),1)
        h=(A.sum(1)-H[J])
        # Maximize the worst normalized slack, then check both sides in integers.
        lp=linprog(np.r_[np.zeros(1024),-1.],A_ub=np.c_[-A/scale[:,None],np.ones(len(J))],
                   b_ub=-h/scale,A_eq=np.r_[np.ones(1024),0][None,:],b_eq=[716],
                   bounds=[(0,1)]*1024+[(None,None)],method='highs')
        if not lp.success:continue
        w=-lp.ineqlin.marginals/scale
        w=np.rint(1000000*w/w.max()).astype('int64')
        if np.sort(w@A)[-716:].sum()<w@h:
            proof.append([[i for i,t in zip(J,w) if t],w[w>0].tolist()])
            separated+=1
            continue
        idx=np.argsort(-lp.x[:-1])[:716]
        z=np.full(1024,-1)
        z[idx]=y[idx]
        count=int(np.count_nonzero(verdict(d,z)))
        if count>lo:
            lo=count
            rows=idx.tolist()
    live=np.flatnonzero(~blocked(len(d),proof))
    hi=min(obj['hi'],max(int(x).bit_count() for x in live))
    return dict(lo=lo,hi=hi,rows=rows,proof=proof),separated

k=int(sys.argv[1])
n=0
exact=[]
for m in [10,20]:
    closed=0
    for name,s,y,d,obj in panels(m):
        if k==275:check(s,y,m,'recovery',obj)
        if obj['lo']==obj['hi']:
            closed+=1
            continue
        n+=1
        if k==275:print(name,obj['lo'],obj['hi'],len(obj['proof']))
        else:
            live=np.flatnonzero(~blocked(m,obj['proof']))
            groups=[int(x) for x in live if int(x).bit_count()==obj['lo']+1]
            if k==276:print(name,'live',len(groups),'target',obj['lo']+1)
            else:
                new,count=improve(d,y,obj,groups)
                check(s,y,m,'recovery',new)
                assert obj['lo']<=new['lo']<=new['hi']<=obj['hi']
                closed+=new['lo']==new['hi']
                print(name,len(groups),count,new['lo'],new['hi'])
                Path('/tmp/'+name+'277.json').write_text(json.dumps(new))
    exact.append(closed)
assert n==8
if k==277:print('PASS' if exact[0]>=35 and exact[1]>=34 else 'HOLD','exact m10 m20',*exact)
else:print('PASS',('72 verified 8 open' if k==275 else '8 open panels classified by live coalition count'))
