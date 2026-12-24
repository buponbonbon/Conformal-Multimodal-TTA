from check import load,HASH
from pathlib import Path
import json,subprocess,csv
import numpy as np
from scipy.stats import rankdata
HASH['Soh']='aa594d87fc23cb0bb4673869225e566c3009b36d41ad8185443a781d27cd32b6'
out=Path('results/E025')
out.mkdir()
js="""
const audit=require('./audit_web/core.js'),d=JSON.parse(require('fs').readFileSync(0,'utf8'))
const start=performance.now(),result=audit.nextCase(d,2),ms=performance.now()-start
const all=d.y.map((_,i)=>Math.max(...[true,false].map(x=>{
    const a=audit(d,2,{[i]:x})
    return a.hi.value-a.lo.value
})))
console.log(JSON.stringify([result,ms,all]))
"""
with (out/'next.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('dataset cases candidates width optimum rank_baseline extra_fraction error ms'.split())
    for name in HASH:
        d,_=load(name)
        r,ms,all_widths=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(d).encode()))
        ranks=[rankdata(d[g],axis=1).mean(0) for g in ('A','B')]
        baseline=all_widths[np.argmax(np.abs(ranks[0]-ranks[1]))]
        err=abs(r['best']-min(all_widths))
        assert err<=1e-10 and r['count']<=4 and r['best']<=r['width']
        if r['index'] is not None:
            assert abs(all_widths[r['index']]-min(all_widths))<1e-10
        w.writerow([name,len(all_widths),r['count'],r['width'],r['best'],baseline,(baseline-r['best'])/r['width'],err,ms])
