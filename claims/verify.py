from pathlib import Path
import csv,json,sys,subprocess
from itertools import product
import numpy as np
from scipy.stats import rankdata
from fragility import claims
sys.path.insert(0,'a3')
from replay import load

def execute(inputs):
    js="""const {contrast,assess}=require('./claims/engine.js')
    const data=JSON.parse(require('fs').readFileSync(0,'utf8'))
    console.log(JSON.stringify(data.map(([x,l,r,m])=>assess(Array.isArray(x)?x:contrast(x),l,r,100,m))))"""
    return json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(inputs).encode()))

def verify():
    rng=np.random.default_rng(3501)
    states=np.array(list(product([0,1],repeat=8)))
    p=states.sum(1)
    inputs=[]
    for _ in range(100):
        a,b=rng.integers(0,5,(2,8))
        y=rng.permutation([0,1]*4)
        data=dict(A=a.tolist(),B=b.tolist(),y=y.tolist())
        for size in (0,5,8):
            lock=rng.choice(8,size,replace=False)
            l=[int(y[i]) if i in lock else None for i in range(8)]
            for r in range(3):inputs.append((data,l,r,1))
    for (data,l,r,_),o in zip(inputs,execute(inputs)):
        def count(x):
            a=np.array(x)
            q=2*(a[:,None]>a)+(a[:,None]==a)
            return ((states@q)*(1-states)).sum(1)
        margin=10000*(count(data['B'])-count(data['A']))-200*p*(8-p)
        known=np.array([v is not None for v in l])
        used=((states!=np.array(l))&known).sum(1)
        ok=used<=r
        bad=ok&(margin<=0)
        assert margin[ok].min()==o['best']['margin']
        assert o['guaranteedClasses']==bool(((p[ok]>0)&(p[ok]<8)).all())
        for w in [o['best'],o['blocker']]:
            if w:
                i=int(''.join(map(str,w['z'])),2)
                assert ok[i] and margin[i]==w['margin'] and used[i]==w['u']+w['v']
        assert bool(o['blocker'])==bool(bad.any())
        if bad.any():
            assert o['blocker']['margin']<=0
            assert o['minChecks']==r-used[bad].min()+1
            # Even the most favorable new answers can spend at most one unit per query.
            from itertools import combinations
            for t in range(min(o['minChecks'],(~known).sum()+1)):
                for subset in combinations(np.flatnonzero(~known),t):
                    for answers in product([0,1],repeat=t):
                        assert ((used[bad]+(states[bad][:,list(subset)]!=np.array(answers)).sum(1))<=r).any()
    return len(inputs)

if __name__=='__main__':
    count=verify()
    out=Path('results/E036')
    out.mkdir()
    radii=[0,1,2,5]
    with open('results/E034/pairs.csv') as f:ref=list(csv.DictReader(f))
    with (out/'residual.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['dataset','B','A',*['cert_r'+str(r) for r in radii]])
        for row,(ds,B,A,y,b,a) in zip(ref,claims(Path(sys.argv[1])),strict=True):
            assert (ds,B,A)==(row['cohort'],row['B'],row['A'])
            data=dict(A=a.tolist(),B=b.tolist(),y=y.tolist())
            result=execute([(data,data['y'],r,1) for r in radii])
            cert=[int(o['best']['margin']>0) for o in result]
            assert cert==[int(r<int(row['lose_001'])) for r in radii]
            w.writerow([ds,B,A,*cert])
        _,z,a,b,_=load(Path(sys.argv[2]))
        d=np.rint(2*(rankdata(b,axis=1)-rankdata(a,axis=1))).astype(int)
        for j in range(-1,5):
            panel=d[np.arange(5)!=j]
            res=execute([(panel.sum(0).tolist(),z.tolist(),r,len(panel)) for r in radii])
            w.writerow(['NIH_'+str(j+1),'votes','single',*[int(o['best']['margin']>0) for o in res]])
    print(count)
