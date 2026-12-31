# RUN 465 Exhaustive V19 paired checks against enhanced PF and B+.
from tree19 import Tree
import numpy as np,sys,json,itertools
from scipy.stats import rankdata
from ab18 import Tail
from strong18 import Strong
from pathlib import Path
rng=np.random.default_rng(465)
bits=np.array(list(itertools.product([0,1],repeat=8)))
wins=ties=0;example={}
for trial in range(32):
    S=rng.integers(5,size=(4,2,8))
    R=(2*rankdata(S,axis=2)).astype(int)
    d=R[:,0]-R[:,1]
    o=np.array([1]*4+[0]*4);y0=rng.integers(2,size=4);c=rng.integers(1,5,size=8)
    pred=[]
    for z in bits:
        diff=S[:,:,z==1][:,:,:,None]-S[:,:,z==0][:,:,None,:]
        v=((diff>0)*2+(diff==0)).sum((2,3))
        pred.append(50*(v[:,0]-v[:,1])>z.sum()*(8-z.sum()))
    pred=np.array(pred)
    for e,r in [(1,0),(3,1)]:
        ref=Tail(d,o,c,e,r);guard=Strong(d,o,c,e,r)
        for b in [2,4,6,8]:
            for reply in bits[:16,4:]:
                y=np.r_[y0,reply];vals=[];actions=[]
                for a in [ref,guard,Tree(d,o,c,e,r)]:
                    s=a.run(y,b,'B')
                    assert (s-o)@c<=b
                    ok=(((bits!=y)@(s>0).astype(int))<=e)&(((bits!=y)@(s==2).astype(int))<=r)
                    v=int((np.ptp(pred[ok].astype(int),axis=0)==0).sum())
                    assert v==a.val(y,s)
                    vals.append(v);actions.append(np.flatnonzero(s-o).tolist())
                assert vals[2]>=vals[1]>=vals[0]
                if vals[2]>vals[1]:
                    wins+=1
                    if not example:example=dict(scores=S.tolist(),labels=y.tolist(),cost=c.tolist(),e=e,r=r,b=b,values=vals,actions=actions)
                else:ties+=1
Path('results/E'+sys.argv[1]+'/example.json').write_text(json.dumps(example))
print('PASS' if wins else 'HOLD',wins,'strict',ties,'ties and zero losses')
