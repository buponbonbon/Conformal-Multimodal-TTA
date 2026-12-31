# RUN 500 Verify AUROC threshold-two construction on every partial observation for k=2..8.
import numpy as np,itertools
from joint12 import scan
from scipy.stats import rankdata
total=0
for k in range(2,9):
    # ascending order in model A is negatives, hidden, positive
    a=np.r_[np.arange(k),2*k,np.arange(k,2*k)]
    b=np.r_[np.arange(k,2*k),2*k,np.arange(k)]
    d=np.array([2*(rankdata(a)-rankdata(b))],dtype=np.int64)
    for h in itertools.product((-1,0,1),repeat=k):
        y=np.r_[np.zeros(k,int),1,h]
        l,u=scan(d,y.clip(0),(y>=0).astype(int),1,0)
        assert bool(l[0]>0)==(h.count(1)>=2) and u[0]>0
        total+=1
print('PASS threshold two on',total,'partial archives, k=2..8')
