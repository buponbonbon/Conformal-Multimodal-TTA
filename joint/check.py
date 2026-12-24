import json,subprocess
from itertools import product
from pathlib import Path
import numpy as np

def run(batch):
    js=Path('claims/engine.js').read_text()+Path('claims/frontier.js').read_text()+Path('joint/joint.js').read_text()+"""
    const inputs=JSON.parse(require('fs').readFileSync(0,'utf8'))
    console.log(JSON.stringify(inputs.map(([y,b,a,c,r])=>joint([a,c].map(A=>contrast({y,A,B:b})),y,r))))
    """
    return json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(batch).encode()))

if __name__=='__main__':
    rng=np.random.default_rng(4201)
    z=np.array(list(product((0,1),repeat=8)))
    p=z.sum(1)
    inputs=[]
    for j in range(200):
        y=rng.permutation([0,1]*4)
        b,a,c=rng.integers(0,6,(3,8))
        if j%2:b=3*y+rng.integers(0,3,8)
        for r in range(3):inputs.append([y.tolist(),b.tolist(),a.tolist(),c.tolist(),r])
    stats=dict(tests=len(inputs),feasible=0,exact=0,stronger_lower=0,improved_control=0)
    for (y,b,a,c,r),ans in zip(inputs,run(inputs),strict=True):
        def count(scores):
            s=np.array(scores)
            mat=2*(s[:,None]>s)+(s[:,None]==s)
            return ((z@mat)*(1-z)).sum(1)
        bad=100*(count(b)-np.maximum(count(a),count(c)))<=2*p*(8-p)
        safe=((z@(z[bad]!=y).T)>r).all(1)
        assert bool(safe.any())==ans['possible']
        if not safe.any():continue
        stats['feasible']+=1
        optimum=int(p[safe].min())
        assert ans['lower']<=optimum<=ans['upper']<=ans['control']<=ans['union']
        assert safe[sum(1<<(7-i) for i in ans['ids'])]
        stats['exact']+=int(ans['lower']==ans['upper'])
        stats['stronger_lower']+=int(ans['lower']>max(ans['single']))
        stats['improved_control']+=int(ans['upper']<ans['control'])
    out=Path('results/E042')
    out.mkdir()
    (out/'summary.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
