from portfolio import *
from scipy.optimize import milp,Bounds,LinearConstraint
def ceiling(d,y,b):
    n=len(y)
    sign=verdict(d,y)
    A=np.maximum(d*sign[:,None]*(2*y-1),0)
    s=abs(d).sum(1)//2
    def opt(h):
        h=np.maximum(h,0)
        mat=np.c_[A,-np.diag(h)]
        r=milp(np.r_[np.zeros(n),-np.ones(len(d))],integrality=1,bounds=Bounds(0,1),
            constraints=[LinearConstraint(mat,0,np.inf),LinearConstraint(np.r_[np.ones(n),np.zeros(len(d))],0,b)],
            options=dict(time_limit=5,mip_rel_gap=0.))
        if not r.success:return None
        x=np.rint(r.x).astype(int)
        assert (mat@x>=0).all() and x[:n].sum()<=b
        return x[n:].sum(),np.count_nonzero(verdict(d,np.where(x[:n],y,-1)))
    upper=opt(s+np.where(sign>0,1,-n*n//200))
    lo=upper[1] if upper else 0
    hi=upper[0] if upper else len(d)
    if lo<hi:
        lower=opt(s+np.where(sign>0,1+n*n//200,0))
        if lower:lo=max(lo,lower[1])
    return lo,hi
if __name__=='__main__':
    with open('results/E219/brackets.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['key','b','fast','lo','hi'])
        for r in csv.DictReader(open('results/E218/counts.csv')):
            k=r['source'];b=int(r['budget'])
            S=np.load('/tmp/nat_'+k+'.npy');y=np.load('/tmp/truth_'+k+'.npy')
            d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
            lo,hi=ceiling(d,y,b)
            assert max(map(lambda m:int(r[m]),names))<=hi
            w.writerow([k,b,r['fast'],max(lo,*[int(r[m]) for m in names]),hi]);f.flush()
