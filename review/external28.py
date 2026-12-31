# RUN 522 Three independent benchmark sources with fixed worker vote rule, simulated durations.
from fast28 import *
import sys,json,pandas as pd,hashlib,urllib.request,os
from pathlib import Path
base=Path(os.environ.get('LABEL_CACHE','cache'))
base.mkdir(exist_ok=True)
hashes=json.loads(Path(__file__).with_name('hash28.json').read_text())
def load(name,folder):
    p=base/name
    key=folder+'/'+name if name!='index.json' else 'dataset_indexing/imdb_test_set_index_to_filename.json'
    if not p.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/cleanlab/label-errors/main/'+key,p)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[name]
    return json.loads(p.read_text()) if name.endswith('json') else np.load(p)
rows=[]
for src in ['mnist','20news','imdb']:
    votes=load(src+'_mturk.json','mturk')
    prob=load(src+'_test_set_pyx.npy','cross_validated_predicted_probabilities')
    label=load(src+'_test_set_original_labels.npy','original_test_labels')
    if src=='imdb':mapping={'test/'+a[:-4]:i for i,a in enumerate(load('index.json',''))}
    ix=[];ans=[]
    for rec in votes:
        i=mapping[rec['id']] if src=='imdb' else rec['id']
        z=rec['given_original_label']
        g=rec['our_guessed_label']
        if src=='imdb':z,g=int(z=='Positive'),int(g=='Positive')
        assert label[i]==z
        ix.append(i);ans.append((g if rec['mturk']['guessed']>=3 else z)%2)
    assert len(set(ix))==len(ix)
    y=label[ix].astype(int)%2
    ans=np.array(ans)
    prob=prob[ix,1::2].sum(1)
    d=contrast(np.array([s for cut in range(5,100,5) for s in [prob,(prob>=cut/100).astype(float)]]))
    print(src,len(y),sum(y!=ans),len(set(tuple(a) for a in d)),flush=True)
    for seed in range(522,542):
        c=np.random.default_rng(seed).integers(1,3,size=len(y))
        for b in (8,16,32,64):
            ref,safe,size,blocked=simulate(d,y,ans,c,b,'safe')
            free=simulate(d,y,ans,c,b,'free')[1]
            static=simulate(d,y,ans,c,b,'static')[1]
            rows.append([src,seed,b,ref,safe,free,static,size,blocked])
    x=pd.DataFrame(rows,columns='src seed budget ref safe free static size blocked'.split())
    x.to_csv('results/E'+sys.argv[1]+'/external.csv',index=False)
    g=x[x.src==src]
    for k in ['ref','free','static']:
        print(src,k,int(g[k].sum()),sum(g.safe>g[k]),sum(g.safe==g[k]),sum(g.safe<g[k]),sum(g.safe-g[k]),flush=True)
print('PASS safety, gains',x.assign(gain=x.safe-x.ref).groupby('src').gain.sum().to_dict())
