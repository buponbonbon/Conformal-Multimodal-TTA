# RUN 277b Exploratory expansion to all surviving groups at each target, same eight development cells and unchanged thresholds.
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
    for mask in groups:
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


exact=[]
for m in [10,20]:
    closed=0
    for name,s,y,d,obj in panels(m):
        if obj['lo']==obj['hi']:
            closed+=1
            continue
        old=json.loads(Path('/tmp/'+name+'277.json').read_text())
        check(s,y,m,'recovery',old)
        for t in range(old['lo']+1,old['hi']+1):
            live=np.flatnonzero(~blocked(m,old['proof']))
            masks=[int(v) for v in live if int(v).bit_count()==t]
            old,count=improve(d,y,old,masks)
            check(s,y,m,'recovery',old)
            print(name,t,len(masks),count,old['lo'],old['hi'])
            if old['lo']==old['hi']:break
        closed+=old['lo']==old['hi']
        Path('/tmp/'+name+'277b.json').write_text(json.dumps(old))
    exact.append(closed)
print('PASS' if exact[0]>=35 and exact[1]>=34 else 'HOLD','exact m10 m20',*exact)
