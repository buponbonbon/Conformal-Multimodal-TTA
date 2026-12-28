# RUN 386c Shared fractional purchase exclusions. Require at least 50 further nonzero closures and no inconsistent endpoints.
from upper import *
from itertools import combinations
def group(d,y,o,c,e,r,bs,full,low):
    masks=upper(d,y,o,c,e,r,bs,full,True)
    p=y.sum();n=len(y)
    F=50*(d@y)-p*(n-p);sign=np.where(F>0,1,-1)
    G=np.maximum(0,sign[:,None]*(50*d+2*p-n)*(2*y-1)-(F>0)[:,None]*((o==0).sum()+e))
    g=G[:,o==0];prices=c[o==0]
    demand=g.sum(1)-sign*F+(F>0)
    if r and o.any():demand+=G[:,o==1].max(1)
    ans=[]
    for B,mask,L in zip(bs,masks,low):
        ids=np.flatnonzero(mask)
        U=len(ids)
        assert U>=L
        if U>L and B<prices.sum():
            for k in range(U,int(L),-1):
                J=np.array(list(combinations(ids,k)))
                need=demand[J].sum(1)
                cost=g[J].sum(1)
                order=np.argsort(-cost*(60//prices),axis=1)
                cash=prices[order].cumsum(1)
                row=np.arange(len(J));j=(cash<=B).sum(1)
                val=np.take_along_axis(cost,order,axis=1)
                left=prices[order[row,j]]-(cash[row,j]-B)
                cover=np.where(cash<=B,val,0).sum(1)+left*val[row,j]//prices[order[row,j]]
                if (cover>=need).any():break
                U-=1
        ans.append(U)
    assert (np.diff(ans)>=0).all()
    return ans
out=Path('results/E'+sys.argv[1]);scan=compile_scan()
def calc(d,y,o,c,e,r,a):
    l,h=scan(d,y,o+1,e,r)
    return group(d,y,o,c,e,r,a.budget.tolist(),(l>0)|(h<=0),a.value.tolist())
gen=np.random.default_rng(382)
tiny=pd.read_csv('results/E382/exact.csv').rename(columns={'archive':'value'})
for trial in range(32):
    R=(2*rankdata(gen.integers(4,size=(4,2,8)),axis=2)).astype(int)
    y,o=gen.integers(2,size=(2,8));c=gen.integers(1,5,size=8)
    for (e,r),a in tiny[tiny.trial==trial].groupby(['e','r']):
        # Force group tests even where the true optimum is known.
        upper_tiny=calc(R[:,0]-R[:,1],y,o,c,int(e),int(r),a.assign(value=0))
        assert (a.value.values<=upper_tiny).all()
x=pd.read_csv('results/E386b/bounds.csv')
x['group']=-1
for name,_,y,d,_ in panels(10):
    for seed in (383,384,385):
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for (e,r),a in x[(x.panel==name)&(x.seed==seed)].groupby(['e','r']):
            x.loc[a.index,'group']=calc(d,y,o,c,int(e),int(r),a)
assert (x.value<=x.group).all() and (x.group<=x.upper).all()
x.to_csv(out/'groups.csv',index=False)
pos=x[x.budget>0]
extra=sum((pos.value==pos.group)&(pos.group<pos.upper))
print('by budget',x.assign(equal=x.value==x.group).groupby('budget').equal.sum().tolist())
print('PASS' if extra>=50 else 'HOLD',extra,'further closures, positive budgets',sum(pos.value==pos.group),'of',len(pos))
