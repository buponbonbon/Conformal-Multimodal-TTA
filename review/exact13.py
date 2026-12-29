# RUN 428 Exhaustive new count-bound checks against all actions and direct label completions.
from count13 import count13
from joint12 import *
from scipy.stats import rankdata
rng=np.random.default_rng(428)
bits=np.array(list(itertools.product(range(2),repeat=8)))
checks=0;queries=0
for trial in range(48):
    S=rng.integers(5,size=(4,2,8))
    R=(2*rankdata(S,axis=2)).astype(int)
    d=R[:,0]-R[:,1]
    y,o=rng.integers(2,size=(2,8))
    c=[np.where(o,1,5),np.where(o,5,1),rng.integers(1,6,size=8)][trial%3]
    # Direct positive-negative wins including half ties, strict 0.01 margin
    pred=[]
    for z in bits:
        diff=S[:,:,z==1][:,:,:,None]-S[:,:,z==0][:,:,None,:]
        wins=((diff>0)*2+(diff==0)).sum((2,3))
        pred.append(50*(wins[:,0]-wins[:,1])>z.sum()*(8-z.sum()))
    flipped=bits!=y
    disagree=np.array(pred)!=pred[int(y@2**np.arange(7,-1,-1))]
    fee=bits@c
    for e,r in [(1,0),(1,1),(3,0),(3,1)]:
        state=o+bits
        legal=((state>0).astype(int)@flipped.T<=e)&((state==2).astype(int)@flipped.T<=r)
        certified=~(legal@disagree)
        data=cuts(d,y,o,c,e,r)
        a,t,_=data
        assert ((bits[:,o==0]@a.T>=t)|~certified).all()
        checks+=len(bits)
        for B in range(sum(c)+1):
            exact=certified[fee<=B].sum(1).max()
            assert count13(data,np.ones(4,bool),B)[1]>=exact
            queries+=1
print('PASS',checks,'plans',queries,'budget checks and zero false exclusions')
