# RUN 496 Direct pair comparisons, adaptive and static costs to cover the hindsight envelope.
# RUN 498 Frozen second random batch, same specification.
import numpy as np,itertools,sys,json,pandas as pd
from pathlib import Path
out=Path('results/E'+sys.argv[1])
seed=int(sys.argv[1][:3]);rng=np.random.default_rng(seed)
bits=lambda n:np.array(list(itertools.product((0,1),repeat=n)))
w=bits(7);h=bits(4);plans=bits(7)
rows=[];examples=[]
for trial in range(48):
    S=rng.integers(4,size=(4,2,7));obs=rng.integers(2,size=3);c=rng.integers(1,4,size=7)
    prices=plans@c
    truth=[]
    for y in w:
        d=S[:,:,y==1][:,:,:,None]-S[:,:,y==0][:,:,None,:]
        v=(np.sign(d)+1).sum((2,3))
        truth.append(50*(v[:,0]-v[:,1])>sum(y)*(7-sum(y)))
    truth=np.array(truth)
    for e,r in [(1,0),(2,1)]:
        vals=[]
        for reply in h:
            diff=(w!=np.r_[obs,reply]).astype(int)
            ok=((plans[:,3:]@diff[:,3:].T+diff[:,:3].sum(1))<=e)&((plans[:,:3]@diff[:,:3].T)<=r)
            num=ok.astype(int)@truth
            vals.append(((num==0)|(num==ok.sum(1)[:,None])).sum(1))
        vals=np.array(vals)
        target=np.stack([vals[:,prices<=b].max(1) for b in range(1,9)],axis=1)
        need=np.hstack([target,target-1])
        good=vals[:,:,None]>=need[:,None,:]
        fixed=np.where(good.all(0),prices[:,None],999).min(0)
        dp={}
        for node in sorted(itertools.product((-1,0,1),repeat=4),key=lambda a:a.count(-1)):
            a=np.array(node)
            group=((h==a)|(a==-1)).all(1)
            actions=(plans[:,3:]==(a>=0)).all(1)
            stop=np.where(good[group].all(0)&actions[:,None],prices[:,None],999).min(0)
            for j,t in enumerate(node):
                if t==-1:
                    cost=np.maximum(*[dp[node[:j]+(u,)+node[j+1:]] for u in [0,1]])
                    stop=np.minimum(stop,cost)
            dp[node]=stop
        v=dp[(-1,)*4]
        assert (v<=fixed).all() and (fixed<=c.sum()).all() and (v[8:]<=v[:8]).all()
        assert all((np.diff(z)>=0).all() for z in [v[:8],v[8:],fixed[:8],fixed[8:]])
        for j in range(8):
            rows.append([trial,e,r,j+1,int(target[:,j].max()),int(target[:,j].min()),v[j],fixed[j],v[j+8],fixed[j+8],sum(c)])
            if v[j]>j+1 and len(examples)<1:
                examples.append(dict(trial=trial,scores=S.tolist(),visible=obs.tolist(),prices=c.tolist(),e=e,r=r,B=j+1,target=target[:,j].tolist(),cost=int(v[j])))
x=pd.DataFrame(rows,columns='trial e r B peak floor adaptive static relaxed static_relaxed full'.split())
x.to_csv(out/'price.csv',index=False)
(out/'witness.json').write_text(json.dumps(examples))
print('peak zero',sum(x.peak==0),'excess',sum(x.adaptive>x.B),'static excess',sum(x.static>x.B),'strict adaptive saving',sum(x.static>x.adaptive),'relaxed excess',sum(x.relaxed>x.B),'max extra',max(x.adaptive-x.B))
print('PASS' if examples else 'HOLD','768 values, panels with positive premium',x.loc[x.adaptive>x.B,'trial'].nunique())
