from pathlib import Path
import sys,csv,json,subprocess
import numpy as np
from scipy.stats import rankdata
from fragility import claims
sys.path.insert(0,'a3')
from replay import load

JS="""
const frontier=require('./claims/frontier.js'), {assess}=require('./claims/engine.js')
const [d,prior,actual,radii,m]=JSON.parse(require('fs').readFileSync(0,'utf8'))
const n=d.length,empty=Array(n).fill(null)
const order=d.map((_,i)=>i).sort((i,j)=>Math.abs(d[j])-Math.abs(d[i]))
function apply(ids){
  const l=empty.slice()
  for(const i of ids)l[i]=actual[i]
  return l
}
const rows=radii.map(r=>{
  const check=l=>!assess(d,l,r,100,m).blocker
  const old=assess(d,empty,r,100,m).minChecks
  const t=performance.now()
  const best=frontier(d,empty,r,100,null,m)
  const exact=frontier(d,empty,r,100,actual,m)
  const ms=performance.now()-t
  const priorPlan=frontier(d,empty,r,100,prior,m)
  const transfer=priorPlan.cost===null?null:check(apply(priorPlan.one.concat(priorPlan.zero)))
  let ranked=null
  if(check(actual)){
    let l=0,h=n
    while(l<h){
      const mid=Math.floor((l+h)/2)
      if(check(apply(order.slice(0,mid))))h=mid
      else l=mid+1
    }
    ranked=l
    if(exact.cost===null||best.cost===null||best.cost>exact.cost||exact.cost>ranked||
       !check(apply(exact.one.concat(exact.zero))))throw Error('inconsistent')
  }else if(exact.cost!==null)throw Error('feasibility mismatch')
  return [n,r,old,best.cost,exact.cost,ranked,priorPlan.cost,transfer,Number(ms.toFixed(3))]
})
console.log(JSON.stringify(rows))
"""

def measure(d,prior,actual,radii,m):
    inputs=[d.tolist(),prior.tolist(),actual.tolist(),radii,m]
    return json.loads(subprocess.check_output(['node','-e',JS],input=json.dumps(inputs).encode()))

if __name__=='__main__':
    out=Path('results/E038')
    out.mkdir()
    with open('results/E034/pairs.csv') as f:
        ref=list(csv.DictReader(f))
    with (out/'budgets.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('dataset B A n r old best_case known_answer rank_order prior_plan prior_succeeds two_searches_ms'.split())
        for row,(ds,B,A,y,b,a) in zip(ref,claims(Path(sys.argv[1])),strict=True):
            if ds=='RSNA_clean':continue
            assert (ds,B,A)==(row['cohort'],row['B'],row['A'])
            d=np.rint(2*(rankdata(b)-rankdata(a))).astype(int)
            for result in measure(d,y,y,[0,1,2,5],1):
                assert (result[4] is not None)==(result[1]<int(row['lose_001']))
                w.writerow([ds,B,A,*result])
        y,z,a,b,_=load(Path(sys.argv[2]))
        d=np.rint(2*(rankdata(b,axis=1)-rankdata(a,axis=1))).sum(0).astype(int)
        w.writerow(['NIH','votes','single',*measure(d,y,z,[1],len(a))[0]])
