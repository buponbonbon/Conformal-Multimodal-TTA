import numpy as np,itertools,json
from pathlib import Path
rng=np.random.default_rng(14401)
Z=np.array(list(itertools.product([0,1],repeat=3)))
trees=[(i,j,k) for i in range(3) for j in range(3) for k in range(3) if i!=j and i!=k]
out=Path('results/E144')
def score(t):
    a=[]
    for i,j,k in trees:
        key=2*Z[:,i]+np.where(Z[:,i],Z[:,k],Z[:,j])
        a.append(int(sum(2 for v in range(4) if not t[key==v].any())))
    return max(a),max(x for x,(_,j,k) in zip(a,trees) if j==k),trees[a.index(max(a))]
tab=[score(np.array(t)) for t in itertools.product([0,1],repeat=8)]
assert max(a-b for a,b,_ in tab)==2
for n in range(5,11):
 for trial in range(30000):
    B,A=rng.integers(0,5,(2,n))
    if min(B.max(),A.max())<2:continue
    Y=np.column_stack([Z,np.tile(rng.integers(0,2,n-3),(8,1))])
    p=Y.sum(1)
    def auc(x):return ((Y@(2*(x[:,None]>x)+(x[:,None]==x)))*(1-Y)).sum(1)
    a=50*(auc(B)-auc(A))>p*(n-p)
    f=np.ones(8,bool)
    for u in [1,4]:
        b=B>=2;c=A>=2
        U=u*p+(5-u)*b.sum();W=u*p+(5-u)*c.sum()
        f&=500*((Y@b)*W-(Y@c)*U)>U*W
    t=a&f
    x,y,tree=tab[int(''.join(map(str,t.astype(int))),2)]
    if x-y==2:
        result=dict(n=n,trial=trial,B4=B.tolist(),A4=A.tolist(),observed=Y[0,3:].tolist(),AUROC=a.astype(int).tolist(),F=f.astype(int).tolist(),joint=t.astype(int).tolist(),adaptive=x,fixed=y,tree=tree)
        print(result)
        (out/'case.json').write_text(json.dumps(result,indent=2)+'\n')
        quit()
raise ValueError('No example')
