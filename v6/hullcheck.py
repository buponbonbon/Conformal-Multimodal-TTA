# RUN 357 All radii on tiny instances, witness attainability, real panels vs net-shift reference.
from live import *
from tiny import cases,direct
from net import bounds
from hull import extreme
from scipy.stats import rankdata
def check(d,y,S,e,l,h):
    for target,side in [(l,1),(h,-1)]:
        for j,row in enumerate(d):
            v,z=extreme(row,y,S,e,side)
            assert int(np.count_nonzero(S&(y!=z)))<=e
            p=sum(z)
            assert 50*int(row@z)-p*(len(y)-p)==v==target[j]
z=np.arange(128)[:,None]>>np.arange(7)&1
count=0
for s,y,c in cases():
    score=direct(s,z)
    ranks=(2*rankdata(s,axis=2)).astype(int)
    d=ranks[:,0]-ranks[:,1]
    for S in z.astype(bool):
        dist=(z!=y)@S.astype(int)
        for e in range(int(S.sum())+1):
            sub=score[dist<=e]
            check(d,y,S,e,sub.min(0),sub.max(0))
            count+=8
print('tiny',count)
real=0
for name,s,y,d,o in panels(10):
    S=np.arange(1024)<716
    for e in [0,1,10,100,716]:
        check(d,y,S,e,*bounds(d,y,S,e));real+=20
print('PASS attained extrema',count,real)
