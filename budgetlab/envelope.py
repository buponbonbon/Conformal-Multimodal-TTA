"""Rank-loss envelope at the realized prevalence. No enumeration of PASS slopes."""
from tangent import *
def sandwich(d,y,b):
    n=len(y);p=int(y.sum());r=n-b
    s=verdict(d,y)
    margin=(50*(d@y)-p*(n-p))*s-(s>0)
    delta=(50*d+2*p-n)*s[:,None]*(2*y-1)
    G=np.maximum(delta,0)
    err=[]
    for a,h in zip(delta,margin):
        # On either flip direction alone every subset must preserve the verdict.
        m=0
        for t in (0,1):
            cost=np.sort(a[(y==t)&(a>0)])[:r].cumsum()
            j=np.arange(1,len(cost)+1)
            m=max(m,max(j[cost<=h+j*j],default=0))
        err.append(m*m)
    relax=margin+np.where(s>0,err,0)
    return G,relax,margin
def attempt(d,y,b,lo,hi,plain=False):
    G,relax,margin=sandwich(d,y,b)
    if plain:relax=margin+(verdict(d,y)>0)*(len(y)-b)**2
    n=len(y);m=len(d)
    for h in [relax,margin]:
        if hi==lo:break
        H=np.maximum(G.sum(1)-h,0)
        mat=np.c_[G,-np.diag(H)]
        ans=milp(np.r_[np.zeros(n),-np.ones(m)],integrality=1,bounds=Bounds(0,1),
            constraints=[LinearConstraint(mat,0,np.inf),LinearConstraint(np.r_[np.ones(n),np.zeros(m)],0,b)],
            options=dict(time_limit=2,mip_rel_gap=0.))
        if ans.x is None:continue
        x=np.rint(ans.x[:n]).astype(int)
        assert x.sum()<=b
        lo=max(lo,np.count_nonzero(verdict(d,np.where(x,y,-1))))
        if h is relax and ans.success:hi=min(hi,round(-ans.fun))
        assert lo<=hi
    return lo,hi
def cell(r):
    k,b,a,l,h=r
    b,l,h=map(int,(b,l,h))
    if l<h:
        d=contrasts(np.load('/tmp/nat_'+k+'.npy'),[(i,i+1) for i in range(0,10,2)])
        l,h=attempt(d,np.load('/tmp/truth_'+k+'.npy'),b,l,h)
    return k,b,a,l,h
if __name__=='__main__':
    from multiprocessing import Pool
    rng=np.random.default_rng(22201)
    for i in range(60):
        y=rng.integers(2,size=8)
        d=contrasts(rng.integers(5,size=(6,8)),[(0,1),(2,3),(4,5)])
        for x in map(np.array,product((0,1),repeat=8)):
            G,R,_=sandwich(d,y,x.sum())
            assert np.all((verdict(d,np.where(x,y,-1))==0)|(G@(1-x)<=R))
    rows=list(csv.reader(open('results/E220/brackets.csv')))
    with open('results/E222/tight.csv','w') as f,Pool(3) as pool:
        w=csv.writer(f,lineterminator='\n');w.writerow(rows[0])
        for row in pool.imap(cell,rows[1:]):w.writerow(row);f.flush()
