from itertools import product
from pathlib import Path
import json,subprocess
import numpy as np

def run(batch):
    js="""const {contrast,assess}=require('./claims/engine.js'),frontier=require('./claims/frontier.js')
    const input=JSON.parse(require('fs').readFileSync(0,'utf8'))
    const results=input.map(([data,l,r,bp])=>{
      const d=contrast(data),old=assess(d,l,r,bp).minChecks
      return [old,...[null,data.y].map(plan=>{
        const s=frontier(d,l,r,bp,plan)
        if(s.cost!==null){
          const z=l.slice()
          for(const [v,ids] of [[0,s.zero],[1,s.one]])for(const i of ids){
            if(z[i]!==null||(plan&&plan[i]!==v))throw Error("invalid witness")
            z[i]=v
          }
          if(s.cost!==s.one.length+s.zero.length||assess(d,z,r,bp).blocker)throw Error("invalid certificate")
        }
        return s.cost
      })]
    })
    console.log(JSON.stringify(results))"""
    return json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(batch).encode()))

def check():
    rng=np.random.default_rng(3701)
    n=8
    truth=np.array(list(product([0,1],repeat=n)))
    partial=np.array(list(product([-1,0,1],repeat=n)))
    # mismatches per candidate and assignment
    dist=sum(((partial[:,i,None]>=0)&(partial[:,i,None]!=truth[:,i])).astype('int8') for i in range(n))
    count=(partial>=0).sum(1)
    p=truth.sum(1)
    batch=[];expected=[]
    for _ in range(60):
        a,b=rng.integers(0,6,(2,n))
        y=rng.permutation([0,1]*4)
        responses=rng.integers(0,2,n)
        data=dict(A=a.tolist(),B=b.tolist(),y=y.tolist())
        def pair(x):
            mat=2*(x[:,None]>x)+(x[:,None]==x)
            return ((truth@mat)*(1-truth)).sum(1)
        diff=pair(b)-pair(a)
        order=rng.permutation(n)
        for bp in [0,100,2000]:
            bad=10000*diff<=2*bp*p*(n-p)
            min_dist=np.min(dist[:,bad],axis=1)
            for k in [0,3,6,8]:
                locked=order[:k]
                other=order[k:]
                l=[int(responses[i]) if i in locked else None for i in range(n)]
                match=(partial[:,locked]==responses[locked]).all(1)
                allowed=((partial[:,other]<0)|(partial[:,other]==y[other])).all(1)
                for r in range(3):
                    batch.append([data,l,r,bp])
                    def best(ok):
                        return int(count[ok].min())-k if ok.any() else None
                    ok=match&(min_dist>r)
                    expected.append([best(ok),best(ok&allowed)])
    result=run(batch)
    assert len(result)==len(expected)
    for i,((old,opt,oracle),answer) in enumerate(zip(result,expected)):
        assert [opt,oracle]==answer,(i,old,opt,oracle,answer)
        if opt is not None:assert old<=opt
    summary=dict(states=len(batch),comparisons=2*len(batch),infeasible=sum(x[1] is None for x in result),
                 certified=sum(x[1]==0 for x in result),strict_improvement=sum(x[1] is not None and x[1]>x[0] for x in result))
    out=Path('results/E037')
    out.mkdir()
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)
if __name__=='__main__':check()
