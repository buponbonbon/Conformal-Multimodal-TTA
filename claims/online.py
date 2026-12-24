from pathlib import Path
import json,sys,subprocess
import numpy as np
from scipy.stats import rankdata
sys.path.insert(0,'a3')
from replay import load

js="""
const {assess}=require('./claims/engine.js'),frontier=require('./claims/frontier.js')
const [d,y,answer]=JSON.parse(require('fs').readFileSync(0,'utf8'))
const rows=[]
for(const policy of ['web2','rank','web1','batch']){
  const l=d.map(()=>null)
  let changes=0,initial,failedForecasts=0
  for(let t=0;t<=l.length;t++){
    const o=assess(d,l,1,100,5)
    if(!o.blocker){
      rows.push({policy,images:t,disagreements:changes,failedForecasts})
      break
    }
    const pool=d.map((_,i)=>i).filter(i=>l[i]===null)
    const w=o.blocker
    const impact=i=>(y[i]-w.z[i])*(10000*d[i]-1000*(l.length-2*w.p))
    const absolute=(a,b)=>Math.abs(d[b])-Math.abs(d[a])||a-b
    let i
    if(policy==='web2'||(policy==='batch'&&!t)){
      const s=frontier(d,l,1,100,y,5)
      if(s.cost===null)failedForecasts++
      else initial=s.zero.concat(s.one).sort(absolute)
      if(policy==='web2'&&s.cost!==null)i=initial[0]
    }
    if(policy==='batch'&&initial?.length)i=initial.shift()
    if(i===undefined)i=pool.sort(policy==='rank'||policy==='batch'?absolute:(a,b)=>impact(b)-impact(a)||a-b)[0]
    if(l[i]!==null)throw Error('invalid query')
    l[i]=answer[i]
    changes+=Number(l[i]!==y[i])
  }
}
console.log(JSON.stringify(rows))
"""
y,z,a,b,_=load(Path(sys.argv[1]))
d=np.rint(2*(rankdata(b,axis=1)-rankdata(a,axis=1))).sum(0).astype(int)
rows=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps([d.tolist(),y.tolist(),z.tolist()]).encode()))
print(rows)
assert len(rows)==4 and rows[1]['images']==644 and all(row['images']>=544 for row in rows)
out=Path('results/E041')
out.mkdir()
(out/'online.json').write_text(json.dumps(rows,indent=2)+'\n')
