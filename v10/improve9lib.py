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
