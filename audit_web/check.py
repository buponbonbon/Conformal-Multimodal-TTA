import sys, csv, json, subprocess, hashlib, itertools
from pathlib import Path
import numpy as np
import rdata
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from audit_rank import HASH

def load(name):
    path=Path(sys.argv[1])/(name+'.RData')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==HASH[name]
    df=rdata.read_rda(path)[name]
    paired=name!='Soh'
    group='treatment' if paired else 'country'
    assert df.groupby('case',observed=True).truth.nunique().eq(1).all()
    t=df.pivot(index='case',columns=[group,'reader'],values='rating').sort_index(axis=1)
    n=len(t)
    t=t.dropna()
    x,z=[t[g] for g in t.columns.get_level_values(0).unique()]
    if paired:
        assert x.columns.equals(z.columns)
    y=df.drop_duplicates('case').set_index('case').loc[t.index,'truth'].to_numpy(int)
    return dict(y=y.tolist(),A=x.to_numpy(float).T.tolist(),B=z.to_numpy(float).T.tolist(),paired=paired),n-len(t)

def verify(data,lock):
    js="""const audit=require('./audit_web/core.js'),[data,lock]=JSON.parse(require('fs').readFileSync(0,'utf8'))
    const start=performance.now(),r=audit(data,2,lock)
    console.log(JSON.stringify([r,performance.now()-start]))"""
    r,ms=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps([data,lock]).encode()))
    y=np.array(data['y'])
    n=len(y)
    flips=[f for size in range(3-sum(lock.values())) for f in itertools.combinations(range(int(bool(lock)),n),size)]
    truth=np.tile(y,(len(flips),1))
    if lock.get(0): truth[:,0]^=1
    for i,f in enumerate(flips):
        truth[i,list(f)]^=1
    p=truth.sum(1)
    def direct(rows):
        result=[]
        for row in np.array(rows):
            q=(row[:,None]>row)+0.5*(row[:,None]==row)
            result.append(((truth@q)*(1-truth)).sum(1)/(p*(n-p)))
        return np.array(result)
    a,b=direct(data['A']),direct(data['B'])
    def loo(x):return (x.sum(0)-x)/(len(x)-1)
    base=b.mean(0)-a.mean(0)
    if not lock:assert abs(base[0]-r['initial'])<1e-10
    panels=[base,loo(b)-loo(a)] if data['paired'] else [base,b.mean(0)-loo(a),loo(b)-a.mean(0)]
    scores=np.vstack(panels)*r['sign']
    err=[]
    for key,fn in [('lo',np.min),('hi',np.max)]:
        v=r[key]
        err.extend([abs(fn(scores)-v['value']),abs(scores[v['panel'],flips.index(tuple(sorted(v['flip'])))]-v['value'])])
    assert max(err)<=1e-10
    lo,hi=r['lo']['value'],r['hi']['value']
    assert r['sepLo']<=lo+1e-10 and r['sepHi']>=hi-1e-10
    gain=1-(hi-lo)/(r['sepHi']-r['sepLo'])
    def decision(x):return int(x>0.01+1e-10)
    assert decision(lo)==decision(scores.min())
    return [n,len(a),len(b),len(flips),lo,hi,*r['full'],r['sepLo'],r['sepHi'],gain,decision(lo),decision(r['full'][0]),decision(r['sepLo']),max(err),round(ms,2)]

if __name__=='__main__':
    HASH['Soh']='aa594d87fc23cb0bb4673869225e566c3009b36d41ad8185443a781d27cd32b6'
    out=Path('results/E021')
    out.mkdir()
    with (out/'ranges.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('dataset excluded state n A B sets lo hi fullLo fullHi sepLo sepHi reduction shared full separate error ms'.split())
        for name in HASH:
            data,excluded=load(name)
            for state,lock in [('start',{}),('verified',{0:False}),('corrected',{0:True})]:
                w.writerow([name,excluded,state,*verify(data,lock)])
