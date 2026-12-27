from itertools import product
import numpy as np
from scipy.stats import rankdata
from pathlib import Path
import csv
rng=np.random.default_rng(17501)
Y=np.array(list(product((0,1),repeat=6)))
D=(Y[:,None]!=Y).sum(2)
p=Y.sum(1)
states=[np.array(s) for s in product((-1,0,1),repeat=6) if s.count(-1)>=2]
def pairs(x):return ((Y@(2*(x[:,None]>x)+(x[:,None]==x)))*(1-Y)).sum(1)
counts=np.zeros((7,5),int)
for trial in range(200):
 B,A=rng.integers(0,5,(2,6));B[0]=A[1]=4
 b,a=B>=2,A>=2
 d=rankdata(B)-rankdata(A)
 valid=50*(pairs(B)-pairs(A))>p*(6-p)
 for u in [1,4]:
    U=u*p+(5-u)*sum(b);V=u*p+(5-u)*sum(a)
    valid&=500*((Y@b)*V-(Y@a)*U)>U*V
 dist=D[:,~valid].min(1)
 for s in states:
    ids=np.where(s==-1)[0]
    groups=[sorted([i for i in ids if 2*b[i]+a[i]==j],key=lambda i:d[i]) for j in range(4)]
    ok=np.all((s<0)|(Y==s),axis=1)
    # Maximum robustness radius for every ordered pair and outcome, by direct enumeration.
    reach=np.full((6,2,6,2),-1,int)
    for i in ids:
        for j in ids:
            if i<j:
                m=np.full(4,-1,int)
                np.maximum.at(m,2*Y[ok,i]+Y[ok,j],dist[ok])
                reach[i,:,j,:]=m.reshape(2,2);reach[j,:,i,:]=m.reshape(2,2).T
    for r in range(7):
        counts[r,0]+=1
        if dist[ok].max()<=r:counts[r,1]+=1;continue
        if dist[ok].min()>r:counts[r,2]+=1;continue
        hit=(reach<=r).sum(3)
        score={}
        for i in ids:
            ext=set()
            for g in groups:
                rest=[j for j in g if j!=i]
                if rest:ext.update([rest[0],rest[-1]])
            score[i]=hit[i][:,list(ext)].max(1)
            assert np.array_equal(score[i],hit[i][:,ids[ids!=i]].max(1))
        for g in groups:
            for i,j in zip(g,g[1:]):
                assert score[i][0]<=score[j][0] and score[i][1]>=score[j][1]
        counts[r,3]+=1
        counts[r,4]+=max(sum(v) for v in score.values())>0
with open('results/E175/check.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('cap total fail pass open nonzero'.split())
 for r,row in enumerate(counts):w.writerow([r,*row])
