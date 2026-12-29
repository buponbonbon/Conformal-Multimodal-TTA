import numpy as np,sys,csv
from pathlib import Path
from scipy.stats import rankdata
ids=np.arange(256)
Z=ids[:,None]>>np.arange(8)&1
pop=Z.sum(1)
bits=1<<np.arange(8)
def panels(seed=399):
    gen=np.random.default_rng(seed)
    for i in range(24):
        scores=gen.integers(5,size=(4,2,8))
        y,o=gen.integers(2,size=(2,8));c=gen.integers(1,5,size=8)
        ranks=(2*rankdata(scores,axis=2)).astype(int)
        d=ranks[:,0]-ranks[:,1]
        def wins(a):return ((Z@((a[:,None]>a).astype(int)+(a[:,None]>=a)))*(1-Z)).sum(1)
        F=np.array([50*(wins(a)-wins(b))-pop*(8-pop) for a,b in scores]).T
        assert np.array_equal(F,50*Z@d.T-(pop*(8-pop))[:,None])
        yield i,d,y,o,c,F
def feasible(O,Y,e,r):
    delta=ids^Y
    return (pop[(ids[:,None]|O)&delta]<=e)&(pop[ids[:,None]&O&delta]<=r)
def good(F,ok,Y):
    return ~(ok.astype(int)@((F>0)!=(F[Y]>0)).astype(int)>0)
def save(name,header,rows):
    with open('results/E'+sys.argv[1]+'/'+name+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
