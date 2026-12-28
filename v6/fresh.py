# RUN 365b Close source list literal before first download. Unchanged E365 order and thresholds.
# RUN 365 Locked transfer to 20 further tables and cross-check native oracle. Require positive intervals at all three radii.
import sys
sys.path.insert(0,"v5")
from external import load,sources
from live import *
from net import bounds
from hull import extreme
out=Path('results/E'+sys.argv[1])
from native import compile_oracle
scan=compile_oracle()
sources="""AER/SwissLabor participation -
boot/urine r -
MASS/quine Sex -
carData/Mroz lfp -
AER/CreditCard card expenditure,share
AER/CPS1985 union -
AER/BankWages gender -
AER/CollegeDistance urban -
AER/Fatalities jail -
AER/TeachingRatings tenure -
ISLR/College Private -
ISLR/OJ Purchase StoreID,STORE
ISLR/Hitters League NewLeague
carData/Arrests released -
carData/Cowles volunteer -
carData/Davis sex -
carData/Chile sex -
carData/Wells switch -
carData/Womenlf children -
Ecdat/Smoking smoker -
Ecdat/Benefits ui -
Ecdat/Housing airco -
Ecdat/School choice -
Ecdat/Wages union -
Ecdat/Workinghours participation -
DAAG/possum sex site
palmerpenguins/penguins sex -
survival/lung status inst
survival/veteran status -
survival/colon status id,study
survival/pbc sex id""".splitlines()
def orders(G,h):
    scale=np.maximum(G.sum(1),1)
    order=np.argsort(-h/scale)
    for k in range(1,5):
        J=order[:k]
        lp=linprog(-np.ones(64),A_ub=G[J],b_ub=np.maximum(h[J],0),bounds=(0,1))
        assert lp.success
        yield np.argsort(lp.x,kind='stable')
def curve(d,y,e,bank):
    val=[]
    for b in range(0,65,2):
        best=0
        for idx in bank:
            mask=np.zeros(64,bool);mask[idx[:b]]=True
            lo,hi=bounds(d,y,mask,e)
            assert np.array_equal(scan(d,y,mask,e)[0],[lo,hi])
            best=max(best,int(np.count_nonzero((lo>0)|(hi<=0))))
        val.append(best)
    assert min(np.diff(val))>=0
    return val
data=[]
with open(out/'tables.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['source','e','budget','nominal','adjusted'])
    for spec in sources:
        name=spec.split()[0]
        if len(data)==20:break
        try:d,y,sha=load(spec)
        except Exception as ex:
            print(name,'excluded',type(ex).__name__,str(ex).strip()[:64].strip())
            continue
        print(name,sha)
        G,_,h=sandwich(d,y,0)
        base=list(orders(G,h))
        gains=[]
        for e in (1,2,4):
            adj=list(orders(G,h-np.sort(G)[:,-e:].sum(1)))
            a=curve(d,y,e,base);b=curve(d,y,e,adj)
            assert a[-1]==b[-1]
            gains.append(sum(b)-sum(a))
            for t,l,r in zip(range(0,65,2),a,b):w.writerow([name,e,t,l,r])
        data.append(gains)
        print(name,gains)
print('coverage',len(data))
assert len(data)==20
ci=np.percentile(np.array(data)[np.random.default_rng(365).integers(20,size=(10000,20))].mean(1),[2.5,97.5],axis=0)
print('CI',ci.tolist())
print('PASS' if min(ci[0])>0 else 'HOLD','differences',np.sum(data,axis=0).tolist())
