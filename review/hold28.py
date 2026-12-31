# RUN 525 Fresh fixed-margin transfer to three reserved collections on disjoint panels.
from fast28 import *
import hashlib,sys,os,urllib.request,json,pandas as pd
from pathlib import Path
base=Path(os.environ.get('FRESH_CACHE','fresh'))
manifest=json.loads(Path(__file__).with_suffix('.json').read_text())
for key,sha in manifest.items():
    f=base/key;f.parent.mkdir(parents=True,exist_ok=True)
    if not f.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/cleanlab/label-errors/main/'+key,f)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==sha
rows=[]
for src in ['amazon','caltech256','imagenet']:
    rng=np.random.default_rng(525)
    x=json.loads((base/'mturk'/(src+'_mturk.json')).read_text())
    label=np.load(next(base.glob('original*/'+src+'*')))
    if src!='amazon':
        files=json.loads(next(base.glob('dataset*/'+src+'*')).read_text())
        mapping={s.split('/')[-1]:i for i,s in enumerate(files)}
        assert len(files)==len(mapping)==len(label)
    ids=[];answers=[]
    for rec in x:
        m=rec['mturk']
        if src=='amazon':
            i=rec['id'];names=['negative','neutral','positive']
            a=names.index(rec['given_original_label'].lower())
            z=next((k for k,name in enumerate(names) if m[name]>=3),a)
        else:
            i=mapping[rec['url'].split('/')[-1]]
            a=rec['given_original_label']
            z=rec['our_guessed_label'] if m['guessed']>=3 else a
        assert a==label[i]
        ids.append(i);answers.append(z%2)
    assert len(set(ids))==len(x)
    ids=np.array(ids);answers=np.array(answers);orig=label[ids].astype(int)%2
    start=0;prob=np.zeros(len(x))
    for f in sorted(base.glob('cross*/'+src+'*')):
        A=np.load(f,mmap_mode='r')
        sel=(ids>=start)&(ids<start+len(A))
        prob[sel]=A[ids[sel]-start,1::2].sum(1)
        start+=len(A)
    assert start==len(label) and np.isfinite(prob).all()
    order=rng.permutation(len(x))
    for j in range(len(x)//64):
        ix=order[j*64:j*64+64]
        y=orig[ix];ans=answers[ix];c=rng.integers(1,3,size=64)
        X=np.array([s for cut in range(5,100,5) for s in [prob[ix],(prob[ix]>=cut/100).astype(float)]])
        # Recompute contrasts from pairwise order, including ties.
        D=contrast(X)
        r=np.sign(X[:,:,None]-X[:,None,:]).sum(2).astype(int)
        assert np.array_equal(D,r[::2]-r[1::2])
        d=np.unique(D,axis=0)
        for b in (4,8,16):
            vals=[]
            for arm in ['safe','free','static']:
                ref,z,size,blocked=simulate(d,y,ans,c,b,arm)
                vals.append(z)
            rows.append([src,j,b,len(d),sum(y!=ans),ref,*vals])
    data=pd.DataFrame(rows,columns='src panel b pairs flips ref safe free static'.split())
    g=data[data.src==src]
    for k in ['ref','static','free']:
        u=g.safe-g[k];t=u.groupby(g.panel).sum()
        print(src,k,len(g),int(g[k].sum()),int(u.sum()),sum(t>0),sum(t==0),sum(t<0),sum(g[k]<g.ref),flush=True)
data.to_csv('results/E'+sys.argv[1]+'/fresh.csv',index=False)
print('PASS',len(data),'cases',sum(data.safe-data.ref),'over prefix',sum(data.safe-data.static),'over static')
