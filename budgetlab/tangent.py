from ceiling import *
from scipy.sparse import csr_matrix
def forms(row,y,s):
    n=len(y)
    k=np.arange(2*n+1) if s>0 else np.arange(0,2*n+1,2)
    c=4*(50*row+k[:,None]-n)*s
    h=(4 if s>0 else 0)+s*(k*k-k%2)-np.minimum(c,0).sum(1)
    g=np.maximum(c*(2*y-1),0)
    # same gains are not required across tangents
    return g,h
def exact(d,y,b,lo,hi):
    n=len(y); m=len(d); s=verdict(d,y)
    count=n+m
    pieces=[]
    for j,t in enumerate(s):
        g,h=forms(d[j],y,t)
        if t==1:
            # Prune unattainable tangents even with b best rows
            keep=np.sort(g)[:,::-1][:,:b].sum(1)>=h
            g,h=g[keep],h[keep]
            count+=len(h)
        pieces.append((g,h))
    from scipy.sparse import lil_matrix
    mat=lil_matrix((1+sum(len(h)+(t==1) for (_,h),t in zip(pieces,s)),count))
    mat[0,:n]=-1
    pos=1;off=n+m
    for j,(g,h) in enumerate(pieces):
        L=len(h);ix=np.arange(pos,pos+L)
        if L:mat[pos:pos+L,:n]=g
        if s[j]==1:
            if L:mat[ix,np.arange(off,off+L)]=-h
            mat[pos+L,n+j]=-1;mat[pos+L,off:off+L]=1
            off+=L;pos+=L+1
        else:
            mat[pos:pos+L,n+j]=-h[:,None];pos+=L
    obj=np.zeros(count);obj[n:n+m]=-1
    r=milp(obj,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(mat.tocsr(),np.r_[-b,np.zeros(pos-1)],np.inf),options=dict(time_limit=8,mip_rel_gap=0.))
    if r.x is not None:
        x=np.rint(r.x[:n]).astype(int)
        assert sum(x)<=b
        got=np.count_nonzero(verdict(d,np.where(x,y,-1)))
        lo=max(lo,got)
        if r.success:
            assert got==round(-r.fun)
            hi=min(hi,got)
    assert lo<=hi
    return lo,hi
if __name__=='__main__':
    rng=np.random.default_rng(22101)
    for i in range(30):
        y=rng.integers(2,size=8)
        d=contrasts(rng.integers(5,size=(6,8)),[(0,1),(2,3),(4,5)])
        masks=np.array(list(product((0,1),repeat=8)))
        v=np.array([verdict(d,np.where(x,y,-1)) for x in masks])
        for j,s in enumerate(verdict(d,y)):
            g,h=forms(d[j],y,s)
            assert np.array_equal((np.any if s>0 else np.all)(masks@g.T>=h,axis=1),v[:,j]!=0)
        b=i%9
        goal=(v[masks.sum(1)<=b]!=0).sum(1).max()
        assert exact(d,y,b,0,3)==(goal,goal)
    print('30 exhaustive checks passed',flush=True)
    with open('results/E221/tight.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['key','b','fast','lo','hi'])
        for k,b,a,l,h in list(csv.reader(open('results/E220/brackets.csv')))[1:]:
            b,l,h=map(int,(b,l,h))
            if l<h:
                d=contrasts(np.load('/tmp/nat_'+k+'.npy'),[(i,i+1) for i in range(0,10,2)])
                l,h=exact(d,np.load('/tmp/truth_'+k+'.npy'),b,l,h)
            w.writerow([k,b,a,l,h]);f.flush()
