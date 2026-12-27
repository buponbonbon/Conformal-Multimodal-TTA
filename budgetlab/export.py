"""Local only. Output includes raw labels and scores."""
import argparse,json
from pathlib import Path
import numpy as np
from recovery import contrasts,search
from checkproof import check
def build(scores,y,m):
    S=np.asarray(scores,dtype=float);y=np.asarray(y)
    if S.shape!=(20,1024) or not np.isfinite(S).all() or y.shape!=(1024,) or not np.isin(y,[0,1]).all() or m not in (10,20):
        raise ValueError('Expected 20 x 1024 finite scores, 1024 binary labels and m=10 or 20')
    y=y.astype(np.int64)
    d=contrasts(S,[(i,(i+1)%20) for i in range(0,20,20//m)])
    packet=json.loads(json.dumps(search(d,y,716,'recovery'),default=int))
    check(S,y,m,'recovery',packet)
    return dict(scores=S.tolist(),y=y.tolist(),m=m,packet=packet)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    data=json.loads(args.input.read_text())
    bundle=build(data['scores'],data['y'],data['m'])
    with args.output.open('x') as f:json.dump(bundle,f,allow_nan=False)
    print(bundle['packet']['lo'],bundle['packet']['hi'])
