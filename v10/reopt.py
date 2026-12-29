# RUN 405 Replan every confirmed correction after the first paid review. Require exact equal curves and no refund.
from common10 import *
rows=[]
for i,d,y,o,c,F in panels():
    Y=int(y@bits);O=int(o@bits);fees=Z@c
    D=ids^Y
    total=pop[(ids[:,None]|O)&D]
    checked=pop[ids[:,None]&O&D]
    orig=good(F,(total<=1)&(checked==0),Y).sum(1)
    for j in np.flatnonzero(o):
        b=1<<j
        valid=(ids&b)>0
        new=(total<=2)&(checked==1)&((D&b)>0)
        fresh=feasible(O,Y^b,1,0)
        assert np.array_equal(new[valid],fresh[valid])
        def curve(v):
            a=np.zeros(sum(c)-c[j]+1,int)
            np.maximum.at(a,fees[valid]-c[j],v[valid])
            return np.maximum.accumulate(a)
        x=curve(orig);z=curve(good(F,new,Y^b).sum(1))
        assert np.array_equal(z,curve(good(F,fresh,Y^b).sum(1)))
        rows.extend([i,j,k,int(u),int(v)] for k,(u,v) in enumerate(zip(x,z)))
save('replan','trial corrected remaining old new',rows)
print('PASS',len(rows),'remaining budgets, decrease',sum(x[-1]<x[-2] for x in rows),'increase',sum(x[-1]>x[-2] for x in rows))
