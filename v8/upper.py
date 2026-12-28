# RUN 386b Exploratory budget upper bound via fractional purchase and protected top-r error losses. Require 162 new closures, no contradiction.
import sys,pandas as pd
from nested import *
from scipy.stats import rankdata
sys.path.insert(0,'v3')
from data import panels
def upper(d,y,o,c,e,r,budgets,full,return_masks=False):
    n=len(y);p=int(y.sum())
    F=50*(d@y)-p*(n-p)
    sign=np.where(F>0,1,-1)
    slack=sign*F-(F>0)
    hidden=np.flatnonzero(o==0);known=np.flatnonzero(o==1)
    # Any chosen adverse flips can change p by at most |hidden|+e.
    G=np.maximum(0,sign[:,None]*(50*d+2*p-n)*(2*y-1)-(F>0)[:,None]*(len(hidden)+e))
    allowed=np.zeros((len(budgets),len(d)),bool)
    top=max(budgets);k=np.arange(top+1)
    for j,g in enumerate(G):
        # LCM scaling makes fractional knapsack ordering exact for costs 1..5.
        assert min(c)>=1 and max(c)<=5
        order=hidden[np.argsort(-g[hidden]*(60//c[hidden]),kind='stable')]
        cash=np.r_[0,c[order].cumsum()]
        prefix=np.r_[0,g[order].cumsum()]
        i=np.searchsorted(cash,k,side='right')-1
        left=prefix[-1]-prefix[i]
        active=i<len(order)
        ids=order[i[active]]
        left[active]-=(k[active]-cash[i[active]])*g[ids]//c[ids]
        # r highest initial rows may always be flipped. With u review
        # units at most u more rows can be removed from ordinary risk.
        w=np.sort(g[known])[::-1]
        t=np.r_[0,w,np.zeros(top+e+2,dtype=int)].cumsum()
        risk=t[r]+t[k+e]-t[k+r]
        for b,B in enumerate(budgets):
            allowed[b,j]=min(left[:B+1]+risk[B::-1])<=slack[j]
    if return_masks:return allowed&full
    result=(allowed&full).sum(1)
    assert (np.diff(result)>=0).all()
    return result
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1]);scan=compile_scan()
    def check(d,y,o,c,e,r,bs):
        l,h=scan(d,y,o+1,e,r)
        return upper(d,y,o,c,e,r,bs,(l>0)|(h<=0))
    gen=np.random.default_rng(382)
    tiny=pd.read_csv('results/E382/exact.csv')
    for trial in range(32):
        R=(2*rankdata(gen.integers(4,size=(4,2,8)),axis=2)).astype(int)
        y,o=gen.integers(2,size=(2,8));c=gen.integers(1,5,size=8)
        for (e,r),a in tiny[tiny.trial==trial].groupby(['e','r']):
            assert (a.archive.values<=check(R[:,0]-R[:,1],y,o,c,int(e),int(r),a.budget.tolist())).all()
    data=pd.read_csv('results/E383/blind.csv')
    keys=['panel','seed','e','r','budget']
    p=data.groupby(keys,as_index=False).value.max()
    bs=sorted(data.budget.unique());rows=[]
    for name,_,y,d,_ in panels(10):
        for seed in [383,384,385]:
            rng=np.random.default_rng(seed)
            o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
            c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
            for e in [1,5,10]:
                for r in [0,1]:
                    for b,t in zip(bs,check(d,y,o,c,e,r,bs)):rows.append([name,seed,e,r,b,t])
    x=p.merge(pd.DataFrame(rows,columns=keys+['upper']),on=keys,validate='1:1').merge(pd.read_csv('results/E386/ceilings.csv'),on=keys[:-1],validate='m:1')
    assert len(x)==4536 and (x.value<=x.upper).all() and (x.upper<=x.ceiling).all()
    x.to_csv(out/'bounds.csv',index=False)
    extra=int(((x.value==x.upper)&(x.upper<x.ceiling)).sum())
    print('closed by budget',x.assign(equal=x.value==x.upper).groupby('budget').equal.sum().tolist())
    print('PASS' if extra>=162 else 'HOLD',extra,'new closures, total',extra+1301,'of 4536')
