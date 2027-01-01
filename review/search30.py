# RUN 541 Alternate portfolio price witnesses and candidate purchases, verify lower endpoints independently.
import sys,itertools,tempfile,subprocess,time
from pathlib import Path
sys.path[:0]=['v10','v8']
from improve9lib import panels,solve,scan,bounds,np
import pandas as pd
out=Path('results/E'+sys.argv[1])
x=pd.read_csv('results/E430/comparison.csv')
x['lo']=x.lower9
x['hi']=x.hybrid
def search(d,y,o,c,e,r,z):
 H=np.flatnonzero(o==0);O=np.flatnonzero(o);cost=c[H]
 M,G,h=solve(d,y,o,c,e,r,z.budget.tolist())
 assert (M.sum(1)==z.upper9).all()
 n=len(y);p=int(y.sum())
 v=(50*(d@y)>p*(n-p))
 # Worst imbalance cannot exceed the largest hidden class plus e.
 a=np.maximum(0,G[:,H]-v[:,None]*(max(np.bincount(y[H]))+e))
 t=a.sum(1)-h
 # Reserve e hidden rows. No observed errors needed.
 np.put_along_axis(a,np.argsort(-a)[:,:e],0,axis=1)
 a=np.minimum(a,np.maximum(0,t[:,None])).astype('int64')
 pos=t>0
 for j,(i,row) in enumerate(z.iterrows()):
    B=int(row.budget);lo=int(row.lower9);hi=int(row.hybrid)
    if lo==hi:continue
    ids=np.flatnonzero(M[j]&pos);free=M[j].sum()-len(ids)
    for k in range(hi,lo,-1):
        if k<=free:break
        sets=np.array(list(itertools.combinations(ids,int(k-free))))
        sel=np.zeros((len(sets),10),dtype=np.int64)
        np.put_along_axis(sel,sets,1,axis=1)
        # projected subgradient at the fractional price boundary
        w=sel.astype(float)
        candidates=[]
        for it in range(14):
            W=np.rint(w*100000).astype('int64')
            val=W@a
            order=np.argsort(-val*(60//cost),axis=1)
            cash=np.cumsum(cost[order],axis=1)
            feasible=cash<=B
            take=np.zeros_like(val)
            np.put_along_axis(take,order,feasible.astype('int64'),axis=1)
            remain=B-(take@cost)
            nextrow=order[np.arange(len(sel)),np.minimum(len(cost)-1,feasible.sum(1))]
            left=W@t-(take*val).sum(1)
            ok=left*cost[nextrow]<=remain*val[np.arange(len(sel)),nextrow]
            if not ok.any():break
            w=w[ok];sel=sel[ok];take=take[ok];remain=remain[ok];nextrow=nextrow[ok]
            residual=t-take@a.T
            # rank prospective plans by approximate worst residual
            score=((residual+(G[:,H].sum(1)-h-t))*sel).clip(min=0).sum(1)
            for u in np.argsort(score)[:2]:
                candidates.append((score[u],take[u].copy()))
            grad=(residual-a[:,nextrow].T*(remain/cost[nextrow])[:,None])*sel
            w=np.maximum(0,w+1.4/np.sqrt(it+1)*grad/np.maximum(1,abs(grad).max(1)[:,None]))
            w/=np.maximum(1,w.max(1)[:,None])
        if not ok.any():
            hi=min(hi,k-1)
            continue
        for _,take in sorted(candidates,key=lambda x:x[0])[:8]:
            state=o.copy();state[H]=take
            assert c@(state-o)<=B
            l,u=scan(d,y,state,e,r)
            count=int(((l>0)|(u<=0)).sum())
            if count>lo:
                assert np.array_equal([l,u],bounds(d,y,state,e,r))
                lo=count
            if lo>=k:break
        if lo>=k:break
        if k<=lo+1:break
    x.loc[i,['lo','hi']]=[lo,hi]
def summary(df):
 print('rows',len(df))
 for b,z in df.groupby('budget'):
    old=sum(z.hybrid-z.lower9);new=sum(z.hi-z.lo)
    print(b,old,new,round(100*(1-new/old),2),sum(z.lo-z.lower9),sum(z.hybrid-z.hi),sum(z.lo==z.hi))
start=time.time()
for name,_,y,d,_ in panels(10):
 for seed in [383,384,385]:
    rng=np.random.default_rng(seed);o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
    c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
    for (e,r),z in x[(x.panel==name)&(x.seed==seed)].groupby(['e','r']):
        search(d,y,o,c,int(e),int(r),z)
        x.loc[z.index,'lo']=x.loc[z.index,'lo'].cummax()
        x.loc[z.index,'hi']=x.loc[z.index,'hi'][::-1].cummin()[::-1]
        assert x.loc[z.index].eval('lower9<=lo<=hi<=hybrid').all()
 print(name,round(time.time()-start,1))
x.to_csv(out/'paired.csv',index=False)
summary(x)
z=x[x.budget==512]
print('PASS' if sum(z.hi-z.lo)<=.7*sum(z.hybrid-z.lower9) else 'HOLD','width at 512',sum(z.hi-z.lo),'from',sum(z.hybrid-z.lower9))
