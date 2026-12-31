from margin28 import *
def multi(d,y,u,e):
    p=int(y.sum());n=len(y)
    t=1-2*y
    a=(d*y).sum(1);g=d*t
    def index(s,q):
        den=2*q*(n-q)
        return np.where(den==0,0,-((-K*s)//np.maximum(den,1)))
    def side(sign):
        def pref(x):
            mask=(t==x)&~u
            seq=np.sort(np.where(mask,sign*g,10**10),axis=1)
            acc=np.pad(seq.cumsum(1),((0,0),(1,0)))
            for j in range(min(e,int(mask.sum()))+1):
                repl=seq[:,j,None] if j<n else 10**10
                cost=acc[:,j,None]+np.where(mask,np.maximum(0,repl-sign*g),0)
                yield j,acc[:,j],cost,(mask.sum()-mask.astype(int)>=j)
        h=np.full(len(a),10**12)
        b=np.full(d.shape,10**12);c=b.copy()
        minus=list(pref(-1))
        for j,bj,cj,okj in pref(1):
            for k,bk,ck,okk in minus:
                if j+k>e:continue
                q=p+j-k
                h=np.minimum(h,sign*index(a+sign*(bj+bk),q))
                z=a[:,None]+sign*(cj+ck)
                ok=okj&okk
                b=np.minimum(b,np.where(ok,sign*index(z,q),10**12))
                c=np.minimum(c,np.where(ok,sign*index(z+g,q+t),10**12))
        return h,b,c
    return [np.array([2*K*len(d)+(l+h).sum(0),len(d)-((l<=1000)&(-h>1000)).sum(0)]) for l,h in zip(side(1),side(-1))]
