import numpy as np,csv
from pathlib import Path
from scipy.stats import rankdata
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from math import ceil
# Capped dual of a necessary sign-attack cover over the union of requested labels.
def cover(S,y):
    n=len(y);p=int(y.sum())
    D=(2*(rankdata(S[:,1:],axis=2)-rankdata(S[:,:1],axis=2))).reshape(-1,n).astype(np.int64)
    ok=50*(D@y)>p*(n-p)
    G=np.where(ok[:,None],D,-D)
    # PASS needs min d.y >=1; FAIL needs min (-d).y >= -floor(n^2/200).
    rhs=np.where(ok,1,-(n*n//200))-np.minimum(G,0).sum(1)
    A=G*y-np.minimum(G,0)
    lp=linprog(np.ones(n),A_ub=-csr_matrix(A),b_ub=-rhs,bounds=(0,1),method='highs')
    assert lp.success
    scale=10**10
    w=[max(0,round(-z*scale)) for z in lp.ineqlin.marginals]
    # Python arbitrary precision to avoid rounded LP or overflow influencing the result.
    gain=sum(v*int(r) for v,r in zip(w,rhs))
    penalty=sum(max(0,sum(v*int(r) for v,r in zip(w,col))-scale) for col in A.T)
    lower=max(0,(gain-penalty+scale-1)//scale)
    return lower
with open('results/E198/bounds.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['source','first','all'])
 for file in sorted(Path('/tmp/trajectories194').glob('*.npz')):
    a=np.load(file);S=a['S'];y=a['z']
    w.writerow([file.stem,cover(S[:1],y),cover(S,y)]);f.flush()
