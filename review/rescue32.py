# RUN 588 Quantify adaptive-only feasibility on primary frozen ensemble rankings.
import sys,numpy as np,pandas as pd
from scipy.stats import rankdata
from free32 import formula
sys.path.insert(0,'v3')
from data import panels
M=np.arange(4096);bits=M[:,None]>>np.arange(12)&1
S=bits[7::8];small=bits.sum(1)<=3;Z=bits[small];rows=[]
for name,scores,Y,_,_ in panels(10):
 for j in range(85):
    sl=slice(j*12,j*12+12)
    r=2*rankdata(scores[:,sl],axis=1)
    z=Z^Y[sl].astype(int);p=z.sum(1)
    d=50*(z@(r[::2]-r[1::2]).T)>p[:,None]*(12-p[:,None])
    live=(d[Z.sum(1)<=1]==d[0]).all(0)
    bad=(d[:,live]!=d[0,live]).any(1)
    f,a=formula(12,2,7,M[small][bad].tolist(),[1]*12)
    R=Z[bad]
    ins=S@R.T
    good=~((ins<=2)&(R.sum(1)-ins<=1)).any(1)
    assert f==min(S[good].sum(1),default=np.inf)
    # Enumerate every second batch for every mandatory answer. With k=2 and single-flip stability
    # a one-change mandatory branch is feasible exactly when it may stop immediately.
    values=[]
    for c in bits[:7,:3]:
        E=R[(R[:,:3]==c).all(1)]
        q=S@E.T
        feasible=~((q<=2)&(E.sum(1)-q<=1)).any(1)
        values.append(min(S[feasible].sum(1),default=np.inf))
    assert max(values)==a
    rows.append([name,j,live.sum(),f,a])
x=pd.DataFrame(rows,columns='panel block live fixed adaptive'.split())
x.to_csv('results/E'+sys.argv[1]+'/rescue.csv',index=False)
win=x[(x.fixed==np.inf)&(x.adaptive<np.inf)]
assert len(x)==3060
print('total empty neither finite_strict',len(x),sum(x.live==0),sum(x.adaptive==np.inf),sum((x.fixed<np.inf)&(x.adaptive<x.fixed)))
print('PASS adaptive-only',len(win),'sources',len({s.rsplit('_',2)[0] for s in win.panel}))
