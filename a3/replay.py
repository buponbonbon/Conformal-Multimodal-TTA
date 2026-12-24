"""Run at repository root. Only cohort-level output is saved."""
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.stats import rankdata


def load(root):
    def read(path, digest):
        f = root/path
        assert hashlib.sha256(f.read_bytes()).hexdigest() == digest
        with f.open() as fp:
            return list(csv.DictReader(fp))
    refs = read('four_findings_expert_labels/test_labels.csv',
                '11de130facbebf91ffb0a08225bf7823747255fecacdef2fc84bead5d08b309c')
    votes = read('all_findings_expert_labels/test_individual_readers.csv',
                 'e6193ea748d66857ea2db11765c961eb1f8b21829df73dc9dfc11e9c63caa16c')
    lookup = {r['Image Index']:r for r in refs}
    assert len(lookup)==len(refs)
    scores = {(r['Image ID'],r['Reader ID']):r['Pneumothorax'] for r in votes}
    ids = sorted({i for i,j in scores})
    docs = sorted({j for i,j in scores})
    assert len(ids)==810 and len(docs)==5 and len(scores)==len(votes)==4050
    assert all(lookup[i]['View Position']=='PA' for i in ids)
    binary = {'YES':1,'NO':0}
    y = np.array([int('Pneumothorax' in lookup[i]['Finding Labels'].split('|')) for i in ids])
    z = np.array([binary[lookup[i]['Pneumothorax']] for i in ids])
    a = np.array([[binary[scores[i,j]] for i in ids] for j in docs])
    return y,z,a,a.sum(0)-a,len({lookup[i]['Patient ID'] for i in ids})


def run(root):
    y,z,a,b,patients = load(root)
    up,down = int((z>y).sum()),int((z<y).sum())
    n = len(y)
    def direct(t):
        def auc(s):
            q = s[:,t==1,None]-s[:,None,:][:,:,t==0]
            return ((q>0)+.5*(q==0)).mean((1,2))
        return auc(b)-auc(a)
    raw,final=direct(y),direct(z)
    ranks=rankdata(b,axis=1)-rankdata(a,axis=1)
    rows=[]
    for j in range(-1,5):
        keep=np.arange(5)!=j
        d=ranks[keep].mean(0)
        before,after=raw[keep].mean(),final[keep].mean()
        for t,v in [(y,before),(z,after)]:
            assert abs(d@t/(t.sum()*(n-t.sum()))-v)<1e-10
        def bound(sign):
            cost=sign*d*(1-2*y)
            value=sign*(d@y)
            for label,count in enumerate((up,down)):
                c=cost[y==label]
                opt=linprog(c,A_eq=np.ones((1,len(c))),b_eq=[count],bounds=(0,1))
                assert opt.success and abs(opt.fun-np.sort(c)[:count].sum())<1e-8
                value+=opt.fun
            return sign*value/(z.sum()*(n-z.sum()))
        lo,hi=bound(1),bound(-1)
        assert lo-1e-10<=after<=hi+1e-10
        rows.append(dict(omit=j+1,before=before,after=after,lo=lo,hi=hi))
    result=dict(images=n,patients=patients,initial=int(y.sum()),adjudicated=int(z.sum()),
                up=up,down=down,web_supported=bool(up+down<min(y.sum(),n-y.sum())),panels=rows)
    out=Path('results/E028')
    out.mkdir()
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    run(Path(sys.argv[1]))
