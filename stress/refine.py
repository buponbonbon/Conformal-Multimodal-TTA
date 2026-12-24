"""E062: exact integer tests for a fixed response table, no probability claims."""
from price import *
_,y,s,D=list(cxr())[1]
n=len(y)
assert n==26684 and min(fail(d,y,100) for d in D)==286
# for k>=12454 the cap is >= floor(bp*12454/10000).
def disprove(bp):
    L=12454
    trace=[]
    while True:
        r=L*bp//10000
        if r>=286:return trace
        # cover a block by keeping its smallest cap and largest size
        for step in (40,20,10,5,2,1):
            k=((r+step)*10000-1)//bp
            ok,nodes=exclude(D,y,r,k)
            if ok:
                trace.append([L,k,r,nodes])
                L=k+1
                break
        else:return None
def independent(d,mask,r):
    # Fix number of added positives. Minimize over b and free positives by
    # merging their convex marginal costs, starting with all b removals.
    c=50*d
    pos=mask&(y==1)
    base=c[pos].sum()
    neg=prefix(c[mask&~pos])
    rev=np.sort(-c[pos])
    free=np.sort(c[~mask])
    for a in range(r+1):
        b=r-a
        start=pos.sum()+a-b
        # Undo cheapest removals in reverse order of application
        p=start+np.arange(len(free)+b+1)
        cost=base+neg[a]+rev[:b].sum()+prefix(np.r_[free,-rev[:b]])
        if (cost<=p*(n-p)).any():return False
    return True
out={'excluded':{},'plans':[]}
for bp in [190,185,180,175,170,165,160]:
    t=disprove(bp)
    print(bp,None if t is None else len(t),flush=True)
    if t is None:break
    out['excluded'][bp]=t
best=155
for r in [250,265,275,280,285]:
    for t in [n-2*y.sum(),0]:
        g=np.maximum(0,(2*y-1)*(D*50-t))
        for w in [50,45,40,35,30,55]:
            order=np.argsort(-(w*g[0]+(100-w)*g[1]),kind='stable')
            def test(k):
                m=np.zeros(n,bool)
                m[order[:k]]=True
                return all(passes(d,y,m,r) for d in D)
            h=min(n,((r+1)*10000-1)//(best+1))
            if not test(h):continue
            l=12454
            while l<h:
                k=(l+h)//2
                if test(k):h=k
                else:l=k+1
            m=np.zeros(n,bool)
            m[order[:l]]=True
            assert all(independent(d,m,r) for d in D)
            best=((r+1)*10000-1)//l
            out['plans'].append(dict(bp=best,size=l,r=r,t=t,w=w))
            print(out['plans'][-1],flush=True)
assert best<min(out['excluded'],default=195)
save(62,out)
