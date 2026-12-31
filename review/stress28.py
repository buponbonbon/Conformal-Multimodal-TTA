# RUN 522e Stress distinct contrasts with three and five residual errors.
from general28 import *
import sys,json,pandas as pd,hashlib,urllib.request,os
from pathlib import Path
base=Path(os.environ.get('LABEL_CACHE','cache'))
base.mkdir(exist_ok=True)
hashes=json.loads(Path(__file__).with_name('combined28.json').read_text())
def load(name,folder):
    p=base/name
    key=folder+'/'+name if name!='index.json' else 'dataset_indexing/imdb_test_set_index_to_filename.json'
    if not p.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/cleanlab/label-errors/main/'+key,p)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[name]
    return json.loads(p.read_text()) if name.endswith('json') else np.load(p)
rows=[]
for src in ['mnist','20news','imdb','cifar10','cifar100']:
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
    d=np.unique(d,axis=0)
    span=np.abs(d).sum(0)
    order=np.lexsort((np.arange(len(y)),-span,-fast(d,y,np.zeros(len(y),bool))[3]))
    def replay(z,u,e):
        p=int(z.sum());a=d@z
        changes=d*(1-2*z)
        l=np.full(len(d),K);h=-l
        for j in range(len(d)):
            A=sorted(changes[j,(z==0)&~u]);B=sorted(changes[j,(z==1)&~u])
            for k in range(min(e,len(A))+1):
                for r in range(min(e-k,len(B))+1):
                    q=p+k-r
                    den=max(1,2*q*(len(z)-q))
                    lo=a[j]+sum(A[:k])+sum(B[:r])
                    hi=a[j]+sum(A[len(A)-k:])+sum(B[len(B)-r:])
                    l[j]=min(l[j],-((-K*lo)//den))
                    h[j]=max(h[j],-((-K*hi)//den))
        return np.array([2*K*len(d)-sum(h-l),len(d)-sum((l<=1000)&(h>1000))])
    for e in (3,5):
        for b in (8,16,32,64):
            costs=np.array([np.random.default_rng(seed).integers(1,3,size=len(y)) for seed in range(522,527)])
            prefix=order[:b//2]
            for mode in ('safe','static','free'):
                z=y.copy();u=np.zeros(len(y),bool)
                u[prefix]=True;z[prefix]=ans[prefix]
                cash=b-costs[:,prefix].sum(1)
                first=True
                while True:
                    v,a,w=multi(d,z,u,e)
                    if first:ref=v;first=False
                    if mode=='safe':assert (v>=ref).all()
                    ok=~u
                    if mode=='safe':ok&=(np.minimum(a,w)>=ref[:,None]).all(0)
                    done=np.flatnonzero((cash>=0)&((cash<2)|bool(not ok.any())))
                    if len(done):assert np.array_equal(v,replay(z,u,e))
                    for ix in done:
                        rows.append([src,len(d),e,b,522+ix,mode,*ref,*v])
                        cash[ix]=-1
                    if max(cash)<0:break
                    rank=order if mode=='static' else np.lexsort((np.arange(len(y)),-span,-a[0]-w[0]))
                    i=rank[ok[rank]][0]
                    cash-=costs[:,i];u[i]=True;z[i]=ans[i]
    x=pd.DataFrame(rows,columns='src pairs e budget seed arm base fixed gain count'.split())
    x.to_csv('results/E'+sys.argv[1]+'/sensitivity.csv',index=False)
    for e in [3,5]:
        g=x[(x.src==src)&(x.e==e)]
        assert len(g)==60
        print(src,e,[int(sum((g.gain-g.base)[g.arm==k])) for k in ['safe','static','free']],sum((g['count']-g.fixed)[g.arm=='safe']),flush=True)
print('PASS',len(x),'terminal reproductions')
