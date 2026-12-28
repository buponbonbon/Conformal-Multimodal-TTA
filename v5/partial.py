# RUN 336 False exclusions on partial panels with explicit feasible witness by exhaustive completions, nonempty secant batches. Require zero accepted.
from packet import *
from scipy.stats import rankdata
import subprocess,copy
def real():
    packets=json.loads(Path('results/E312/proofs.json').read_text())
    for m in [10,20]:
        for name,s,y,d,o in panels(m):
            ranks=(2*rankdata(s,axis=1)).astype(int)
            pairs=[[ranks[i].tolist(),ranks[(i+1)%20].tolist()] for i in range(0,20,20//m)]
            for J,proof in packets.get(name,[]):
                yield dict(labels=y.tolist(),pairs=[pairs[j] for j in J],budget=716,proof=proof)
            if m==10:
                for line in Path('results/E321/proofs.jsonl').read_text().splitlines():
                    key,b,J,p=json.loads(line)
                    if name==key and J!='rows':yield dict(labels=y.tolist(),pairs=[pairs[j] for j in J],budget=b,proof=p)
if __name__=='__main__':
    js="""const verify=require('./v5/check.js');let n=0
    require('readline').createInterface({input:process.stdin}).on('line',line=>{
      const [p,expected]=JSON.parse(line);let ok=false
      try{ok=verify(p)}catch(e){}
      if(ok!==expected)throw Error(String(n))
      n++
    }).on('close',()=>console.log(n))"""
    child=subprocess.Popen(['node','-e',js],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def test(p,expected):
        try:ok=verify(p)
        except ValueError:ok=False
        assert ok==expected
        child.stdin.write(json.dumps([p,expected],separators=(',',':'))+'\n')

    rng=np.random.default_rng(336)
    generated=0
    n=7
    z=np.arange(1<<n)[:,None]>>np.arange(n)&1
    for trial in range(50000):
        y=rng.integers(2,size=n)
        s=rng.integers(5,size=(4,n))
        d=contrasts(s,[(0,1),(2,3)])
        flags=50*(z@d.T)>(z.sum(1)*(n-z.sum(1)))[:,None]
        b=3+trial%4
        outcomes=flags[(z[:,:b]==y[:b]).all(1)]
        if not np.all(outcomes==outcomes[0]) or not outcomes[0].any():continue
        j=int(np.flatnonzero(outcomes[0])[0])
        # A true positive comparison makes this a legal secant step. All completions
        # agree on both verdicts, so the purported final exclusion must be false.
        for rep in range(100):
            a=generated+1
            w=[[[j,[[0,3*a]],[[1,7*a]]]]]
            test(dict(labels=y.tolist(),pairs=s.reshape(2,2,n).tolist(),budget=b,proof=[w,[[0,a],[1,2*a],[2,100001-a]]]),False)
            generated+=1
        if generated==100000:break
    child.stdin.close()
    assert int(child.stdout.read())==generated==100000 and child.wait()==0
    print('PASS 100000 false partial-budget certificates on 1000 feasible instances, two checkers')
