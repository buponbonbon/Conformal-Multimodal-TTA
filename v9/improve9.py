# RUN 392b Resolve Python path collision before importing v3. Same protocol.
# RUN 392 Protected purchases and retrospective directional prefixes. No false exclusions. At least 50 additional positive-budget closures.
import sys
sys.path.insert(0,'v8')
from independent import bounds
from upper import *
scan=compile_scan()
def solve(d,y,o,c,e,r,bs):
    n=len(y);p=int(y.sum());F=50*(d@y)-p*(n-p)
    sign=np.where(F>0,1,-1)
    slack=sign*F-(F>0)
    H=np.flatnonzero(o==0);O=np.flatnonzero(o)
    gain=sign[:,None]*(50*d+2*p-n)*(2*y-1)
    G=np.maximum(0,gain-(F>0)[:,None]*(len(H)+e))
    l,h=scan(d,y,o+1,e,r);full=(l>0)|(h<=0)
    allowed=np.zeros((len(bs),len(d)),bool)
    top=max(bs);k=np.arange(top+1)
    assert min(c)>=1 and max(c)<=5
    for j in np.flatnonzero(full):
        g=G[j]
        t=np.r_[0,np.sort(g[O])[::-1],np.zeros(top+e+2,dtype=int)].cumsum()
        ranked=H[np.argsort(-g[H],kind='stable')]
        losses=[];risks=[]
        for q in range(min(e-r,len(H))+1):
            rem=ranked[q:]
            order=rem[np.argsort(-g[rem]*(60//c[rem]),kind='stable')]
            cash=np.r_[0,c[order].cumsum()]
            prefix=np.r_[0,g[order].cumsum()]
            i=np.searchsorted(cash,k,side='right')-1
            left=g[H].sum()-prefix[i]
            active=i<len(order)
            ids=order[i[active]]
            left[active]-=(k[active]-cash[i[active]])*g[ids]//c[ids]
            losses.append(left);risks.append(t[r]+t[k+e-q]-t[k+r])
        L=np.array(losses);R=np.array(risks)
        for i,B in enumerate(bs):
            allowed[i,j]=(L[:,:B+1]+R[:,B::-1]).max(0).min()<=slack[j]
    assert (np.diff(allowed.sum(1))>=0).all()
    return allowed,np.maximum(gain,0),slack
def improve(d,y,o,c,e,r,x):
    bs=x.budget.tolist()
    mask,G,slack=solve(d,y,o,c,e,r,bs)
    H=np.flatnonzero(o==0);O=np.flatnonzero(o)
    base=G[:,H].sum(1)+np.sort(G[:,O],axis=1)[:,-e:].sum(1)-slack
    scale=np.maximum(1,np.maximum(base,G.max(1)))
    best=0;chosen=[];results=[]
    for B,low,M in zip(bs,x.value,mask):
        U=int(M.sum())
        assert low<=U
        if low>=best:best=int(low);chosen=[]
        J=np.flatnonzero(M)
        J=J[np.argsort(base[J]/scale[J],kind='stable')]
        for size in range(best+1,len(J)+1):
            if best==U:break
            subset=J[:size]
            g=G[subset]/scale[subset,None]
            bonus=np.maximum(0,g[:,O]-np.partition(g[:,O],-e-1,axis=1)[:,-e-1,None])
            if r:bonus[np.arange(size),g[:,O].argmax(1)]=0
            score=g.sum(0);score[O]=bonus.sum(0)
            ids=np.argsort(-score/c,kind='stable')
            ids=ids[c[ids].cumsum()<=B]
            s=o.copy();s[ids]+=1
            l,h=scan(d,y,s,e,r)
            v=int(((l>0)|(h<=0)).sum())
            assert v<=U
            if v>best:
                assert np.array_equal([l,h],bounds(d,y,s,e,r))
                best=v;chosen=ids.tolist()
        assert best<=U and c[chosen].sum()<=B
        results.append([best,U,' '.join(map(str,chosen))])
    return results
out=Path('results/E'+sys.argv[1])
gen=np.random.default_rng(382)
tiny=pd.read_csv('results/E382/exact.csv')
for trial in range(32):
    R=(2*rankdata(gen.integers(4,size=(4,2,8)),axis=2)).astype(int)
    y,o=gen.integers(2,size=(2,8));c=gen.integers(1,5,size=8)
    for (e,r),a in tiny[tiny.trial==trial].groupby(['e','r']):
        M,_,_=solve(R[:,0]-R[:,1],y,o,c,int(e),int(r),a.budget.tolist())
        assert (a.archive.values<=M.sum(1)).all()
x=pd.read_csv('results/E386b/bounds.csv')
x['lower9']=-1;x['upper9']=-1;x['rows']=''
for name,_,y,d,_ in panels(10):
    for seed in [383,384,385]:
        rng=np.random.default_rng(seed)
        o=np.zeros(len(y),int);o[rng.permutation(len(y))[:716]]=1
        c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
        for (e,r),a in x[(x.panel==name)&(x.seed==seed)].groupby(['e','r']):
            res=improve(d,y,o,c,int(e),int(r),a)
            for key,vals in zip(['lower9','upper9','rows'],zip(*res)):x.loc[a.index,key]=list(vals)
assert (x.value<=x.lower9).all() and (x.lower9<=x.upper9).all() and (x.upper9<=x.upper).all()
x.to_csv(out/'bounds.csv',index=False)
x=x[x.budget>0]
print('lower gains',sum(x.lower9>x.value),'upper gains',sum(x.upper9<x.upper),'upper alone closures',sum(x.upper9==x.value)-1800)
print('by budget',x.assign(closed=x.lower9==x.upper9).groupby('budget').closed.sum().tolist())
n=sum(x.lower9==x.upper9)
print('PASS' if n>=1850 else 'HOLD',n-1800,'new exact',n,'of',len(x))
