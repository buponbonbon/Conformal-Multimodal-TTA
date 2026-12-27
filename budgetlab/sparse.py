from validate import *
from scipy.sparse import lil_matrix
def refine(d,y,b,lo,hi):
    n=len(y);s=verdict(d,y);m=len(s)
    G,H,M=sandwich(d,y,b)
    cuts=[set([int(y.sum())]) for _ in s]
    F=[forms(row,y,t) for row,t in zip(d,s)]
    for step in [0,1,2,3,4,5,6]:
        cons=[];count=n+m
        for j,t in enumerate(s):
            cons.append((j,G[j],G[j].sum()-H[j]))
            g,h=F[j]
            if t<0:
                for k in cuts[j]:cons.append((j,g[k],h[k]))
            elif step==0:cons.append((j,G[j],G[j].sum()-M[j]))
            elif step>=2:
                stride=[50,25,10,5,1][step-2]
                grid=np.unique(np.r_[np.arange(0,2*n,stride),2*n,np.clip(n-50*d[j],0,2*n)])
                slack=(stride**2+3)//4+1 if stride>1 else 0
                for k in grid:
                    if np.sort(g[k])[-b:].sum()>=h[k]-slack:
                        cons.append((count,g[k],h[k]-slack))
                        count+=1
                # Selector attached to this verdict.
                L=next((i for i in range(len(cons)-1,-1,-1) if cons[i][0]<m),-1)
                cons.append((j,None,count-(len(cons)-L-1)))
        mat=lil_matrix((len(cons)+1,count))
        mat[0,:n]=-1
        for i,(j,g,h) in enumerate(cons,1):
            if g is None:
                mat[i,n+j]=-1
                end=next((k for k,x,z in cons[i:] if k>=n+m and x is not None),count)
                mat[i,h:end]=1
            else:
                mat[i,:n]=g;mat[i,n+j if j<m else j]=-h
        obj=np.zeros(count);obj[n:n+m]=-1
        ans=milp(obj,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(mat.tocsr(),np.r_[-b,np.zeros(len(cons))],np.inf),options=dict(time_limit=1,mip_rel_gap=0.))
        if ans.x is None:continue
        x=np.rint(ans.x[:n]).astype(int)
        assert x.sum()<=b
        got=np.count_nonzero(verdict(d,np.where(x,y,-1)))
        lo=max(lo,got)
        if step and ans.success:hi=min(hi,round(-ans.fun))
        assert lo<=hi
        if lo==hi:break
        for j,t in enumerate(s):
            if t<0:
                g,h=F[j];cuts[j].add(int(np.argmax(h-g@x)))
    return lo,hi
def bench(r):
    k,b,a,l,h,pl,ph,u,v=r
    l,h,b=max(int(pl),int(u)),min(int(ph),int(v)),int(b)
    if l<h:
        path=Path('/tmp/trajectories194/'+k+'.npz')
        if path.exists():
            data=np.load(path);S=data['S'][-1,:,:256];y=data['z'][:256]
        else:S=np.load('/tmp/nat_'+k+'.npy');y=np.load('/tmp/truth_'+k+'.npy')
        d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
        l,h=refine(d,y,b,l,h)
    return k,b,a,l,h
if __name__=='__main__':
    rng=np.random.default_rng(22401)
    for i in range(30):
        y=rng.integers(2,size=8)
        d=contrasts(rng.integers(5,size=(6,8)),[(0,1),(2,3),(4,5)])
        b=i%8+1
        goal=max(np.count_nonzero(verdict(d,np.where(x,y,-1))) for x in product((0,1),repeat=8) if sum(x)==b)
        l,h=refine(d,y,b,0,3)
        assert l<=goal<=h
    from multiprocessing import get_context
    with get_context('spawn').Pool(3) as pool,open('results/E225/out.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('source b fast lo hi'.split())
        for r in pool.imap(bench,list(csv.reader(open('results/E223/test.csv')))[1:]):w.writerow(r);f.flush()
