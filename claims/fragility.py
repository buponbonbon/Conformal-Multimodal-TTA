from pathlib import Path
from itertools import combinations,product
import csv,sys,hashlib
import numpy as np
from scipy.stats import rankdata

names=['DenseNet121','EfficientNetB0','ResNet50']

def load(root):
    files={}
    for line in Path('claims/inputs.sha256').read_text().splitlines():
        digest,name=line.split()
        f=root/name
        assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
        with f.open() as h:
            rows=list(csv.DictReader(h))
            external=name.startswith('rsna')
            key=lambda row:row['patientId'] if external else row['path'].replace(chr(92),'/').split('/')[-1]
            files[name]={key(row):row for row in rows}
            assert len(files[name])==len(rows)==(26684 if external else 502)
    for ds in ['Kermany','RSNA','RSNA_clean']:
        internal=ds=='Kermany'
        pred=[files['models_'+m+'.csv'] for m in ['cxr_densenet121','efficientnet_b0_imagenet','resnet50_imagenet']] if internal else [files['rsna_predictions_'+m+'.csv'] for m in ['densenet121','efficientnet_b0','resnet50']]
        labels=pred[0] if internal else files['rsna_labels.csv']
        assert all(x.keys()==labels.keys() for x in pred)
        ids=[i for i in sorted(labels) if ds!='RSNA_clean' or labels[i]['class'] in ('Normal','Lung Opacity')]
        y=np.array([int(labels[i]['true_label' if internal else 'target_any']) for i in ids])
        if internal:assert all(int(x[i]['true_label'])==v for x in pred for i,v in zip(ids,y))
        else:assert all((labels[i]['class']=='Lung Opacity')==v for i,v in zip(ids,y))
        scores=np.array([[float(x[i]['p_pneumonia' if internal else 'score']) for i in ids] for x in pred])
        assert set(y)=={0,1} and np.isfinite(scores).all()
        yield ds,y,scores

def direct(s,y):
    neg=np.sort(s[y==0])
    return sum(int(np.searchsorted(neg,s[y==1],side=side).sum()) for side in ['left','right'])

def claims(root):
    for ds,y,s in load(root):
        for a,b in combinations(range(3),2):
            if direct(s[a],y)>direct(s[b],y):a,b=b,a
            yield ds,names[b],names[a],y,s[b],s[a]

def distance(y,b,a,delta,strict):
    d=np.rint(2*(rankdata(b)-rankdata(a))).astype(np.int64)
    p=int(y.sum())
    n=len(y)
    up=np.flatnonzero(y==0)
    down=np.flatnonzero(y==1)
    up=up[np.argsort(d[up],kind='stable')]
    down=down[np.argsort(-d[down],kind='stable')]
    U=np.r_[0,d[up].cumsum()]
    V=np.r_[0,d[down].cumsum()]
    start=d@y
    assert start==direct(b,y)-direct(a,y)
    for k in range(n+1):
        u=np.arange(max(0,k-p),min(n-p,k)+1)
        v=k-u
        q=p+u-v
        m=100*(start+U[u]-V[v])-2*delta*q*(n-q)
        good=np.flatnonzero((q>0)&(q<n)&(m<0 if strict else m<=0))
        if len(good):
            j=good[0]
            z=y.copy()
            z[up[:u[j]]]=1
            z[down[:v[j]]]=0
            assert (y!=z).sum()==k
            assert 100*(direct(b,z)-direct(a,z))-2*delta*q[j]*(n-q[j])==m[j]
            return k

def verify():
    rng=np.random.default_rng(3401)
    for i in range(100):
        a,b=rng.integers(0,5,(2,8))
        y=rng.permutation([0,1]*4)
        z=np.array(list(product([0,1],repeat=8)))[1:-1]
        pos=z.sum(1)
        def count(x):
            mat=(x[:,None]>x)*2+(x[:,None]==x)
            return ((z@mat)*(1-z)).sum(1)
        diff=count(b)-count(a)
        for delta,strict in [(1,False),(0,False),(0,True)]:
            valid=100*diff<=2*delta*pos*(8-pos)-int(strict)
            brute=int((z[valid]!=y).sum(1).min()) if valid.any() else None
            assert distance(y,b,a,delta,strict)==brute

if __name__=='__main__':
    verify()
    out=Path('results/E034')
    out.mkdir()
    with (out/'pairs.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('cohort B A n positive delta lose_001 lose_sign reverse undefined'.split())
        for ds,B,A,y,b,a in claims(Path(sys.argv[1])):
            p=y.sum()
            w.writerow([ds,B,A,len(y),p,(direct(b,y)-direct(a,y))/(2*p*(len(y)-p)),
                        distance(y,b,a,1,False),distance(y,b,a,0,False),distance(y,b,a,0,True),min(p,len(y)-p)])
