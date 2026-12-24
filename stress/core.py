import sys,json,csv
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
sys.path[:0]=['claims','a3','joint']
import fragility,replay,check

def save(stage,data):
    p=Path(f'results/E0{stage}')
    p.mkdir()
    (p/'summary.json').write_text(json.dumps(data,indent=2,default=lambda x:x.item())+'\n')

def nih():
    root=Path('/tmp/nih28')
    y,z,a,b,_=replay.load(root)
    votes=list(csv.DictReader(open(root/'all_findings_expert_labels/test_individual_readers.csv')))
    ids=sorted({r['Image ID'] for r in votes})
    pats={r['Image Index']:r['Patient ID'] for r in csv.DictReader(open(root/'four_findings_expert_labels/test_labels.csv'))}
    return y,z,(2*(rankdata(b,axis=1)-rankdata(a,axis=1))).astype(int),np.unique([pats[i] for i in ids],return_inverse=True)[1]

def cxr():
    for ds,y,s in fragility.load(Path('/tmp/cxr34')):
        if ds=='RSNA_clean': continue
        ranks=(2*rankdata(s,axis=1)).astype(int)
        yield ds,y,s,ranks[0]-ranks[1:]

def prefix(x):
    return np.r_[0,np.cumsum(np.sort(x))]

# Minimum over a added and b removed positives, and optimal free prefix.
def passes(d,y,mask,r,bp=100,w=1):
    n=len(y)
    d=d*10000
    pos=mask&(y==1)
    p=pos.sum()
    if min(p,mask.sum()-p)<=r:return False
    u,v=prefix(d[mask&~pos]),prefix(-d[pos])
    f=prefix(d[~mask])
    breaks=np.diff(f)+2*w*bp*(2*np.arange(len(f)-1)+1)
    base=d[pos].sum()
    for a in range(r+1):
        k=p+a-np.arange(r-a+1)
        j=np.searchsorted(breaks,2*w*bp*(n-2*k))
        k+=j
        if (base+u[a]+v[:len(k)]+f[j]<=2*w*bp*k*(n-k)).any():return False
    return True

def fail(d,y,bp,w=1,mask=None):
    if mask is None:mask=np.ones(len(y),bool)
    test=lambda r:passes(d,y,mask,r,bp,w)
    lo,hi=-1,0
    while test(hi):lo,hi=hi,2*hi+1
    while hi-lo>1:
        mid=(hi+lo)//2
        if test(mid):lo=mid
        else:hi=mid
    assert not test(hi) and (not hi or test(hi-1))
    return hi

def curve(ds,y,D,w=1):
    return dict(dataset=ds,n=len(y),lead=[float(d@y/(2*w*y.sum()*(1-y).sum())) for d in D],
        first_failure_bp={bp:[fail(d,y,bp,w) for d in D] for bp in [0,50,100,200,300]})
