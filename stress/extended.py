from core import *
import hashlib,urllib.request,io,subprocess

def modern(repo,pattern,models,key):
    tables=[]
    hashes=[]
    for model in models:
        url='https://raw.githubusercontent.com/'+repo+'/'+pattern.format(model)
        raw=urllib.request.urlopen(url,timeout=60).read()
        hashes.append(hashlib.sha256(raw).hexdigest())
        rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
        t={r[key]:r for r in rows}
        if len(t)!=len(rows):return dict(error='duplicate key',model=model,rows=len(rows),unique=len(t))
        tables.append(t)
    if not all(t.keys()==tables[0].keys() for t in tables):return dict(error='keys differ')
    ids=sorted(tables[0])
    labels=[k[:-5] for k in rows[0] if k.endswith('_true')] if key!='filename' else ['pneumonia']
    out=dict(repo=repo,models=models,sha256=hashes,n=len(ids),tasks={})
    if key!='filename':
        seen={r['Image ID'] for r in csv.DictReader(open('/tmp/nih28/all_findings_expert_labels/test_individual_readers.csv'))}
        out['NIH810_overlap']=len(seen.intersection(ids))
    else:
        seen={r['path'].replace(chr(92),'/').split('/')[-1] for r in csv.DictReader(open('/tmp/cxr34/models_cxr_densenet121.csv'))}
        out['Kermany502_basename_overlap']=len(seen.intersection(ids))
    for name in labels:
        lab,prob=('true_label','prob_pneumonia') if key=='filename' else (name+'_true',name+'_prob')
        y=np.array([[float(t[i][lab]) for i in ids] for t in tables])
        assert (y==y[0]).all() and set(y[0])=={0,1}
        y=y[0].astype(int)
        s=np.array([[float(t[i][prob]) for i in ids] for t in tables])
        assert np.isfinite(s).all() and s.min()>=0 and s.max()<=1
        r=(2*rankdata(s,axis=1)).astype(int)
        out['tasks'][name]=curve(name,y,r[0]-r[1:])
    return out

def lure():
    # Kossen eq. 4 applied separately to two residual means.
    y,z,D,_=nih()
    n=len(z)
    h=D.sum(0)/(10*n)
    rng=np.random.default_rng(5401)
    out=[]
    for tag,weight in [('uniform',np.ones(n)),('targeted',.2+.8*abs(h)/np.mean(abs(h)))]:
        # independent exponential clocks produce successive PPS without replacement
        I=np.argsort(rng.exponential(size=(500,n))/weight,axis=1)
        w=weight[I]
        q=w/np.cumsum(w[:,::-1],axis=1)[:,::-1]
        for m in (100,300,600,n):
            idx=I[:,:m]
            rem=n-np.arange(m)
            v=1 if m==n else 1+(n-m)/(rem-1)*(1/(rem*q[:,:m])-1)
            residual=(z[idx]-y[idx])*v
            prev=y.mean()+residual.mean(1)
            num=h@y/n+(h[idx]*residual).mean(1)
            valid=(prev>0)&(prev<1)
            est=np.divide(num,prev*(1-prev),out=np.zeros_like(prev),where=valid)
            truth=h@z/n/(z.mean()*(1-z.mean()))
            if m==n:assert np.allclose(est,truth)
            out.append(dict(policy=tag,m=m,invalid=sum(~valid),rmse=np.sqrt(np.mean((est[valid]-truth)**2)),
                above01=sum(est>.01),above10=sum(est>.1)))
    return out

def proportional():
    name,y,s,D=list(cxr())[1]
    assert name=='RSNA'
    plan=check.run([[y.tolist(),*s.tolist(),1]])[0]
    n=len(y)
    mask=np.zeros(n,bool)
    mask[plan['ids']]=True
    order=np.argsort(-abs(D).max(0),kind='stable')
    order=order[~mask[order]]
    out={}
    for bp in (10,50,100,200,500):
        lb=plan['lower']
        trace=[lb]
        # Any robust selection must certify every perturbed table at zero errors.
        # Attack the second contrast with a fixed set of at most r flipped answers.
        for _ in range(10):
            r=bp*lb//10000
            if r>=286:
                lb=n+1
                break
            d=D[1]
            neg=np.flatnonzero(y==0)
            pos=np.flatnonzero(y==1)
            neg=neg[np.argsort(d[neg])]
            pos=pos[np.argsort(-d[pos])]
            a=np.arange(r+1)
            p=y.sum()+2*a-r
            cost=100*(prefix(d[neg])[:r+1]+prefix(-d[pos])[:r+1][::-1])-2*p*(n-p)
            u=int(np.argmin(cost))
            alt=y.copy()
            alt[neg[:u]]=1
            alt[pos[:r-u]]=0
            js="""const [d,y]=JSON.parse(require('fs').readFileSync(0,'utf8'))
            console.log(JSON.stringify(require('./claims/frontier.js')(d,y.map(()=>null),0,100,y).cost))"""
            bound=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps([d.tolist(),alt.tolist()]).encode()))
            if bound is None:lb=n+1;break
            if bound<=lb:break
            lb=bound
            trace.append(lb)
        row=dict(lower_trace=trace,excluded=bool(lb>n))
        if lb<=n:
            for k in list(range(0,len(order),250))+[len(order)]:
                m=mask.copy()
                m[order[:k]]=True
                r=m.sum()*bp//10000
                if r>=286:break
                if all(passes(d,y,m,r) for d in D):
                    assert m.sum()>=lb
                    row.update(feasible=m.sum(),r=r)
                    break
        out[bp]=row
    return out

out=dict(lure=lure(),RSNA=proportional())
for name,args in [('ViT',('sogang-cxr-cad/CXR-CAD/3c59d010133d04e85aa7a4e57b9a3a59a2f3414d','checkpoints/{}/test_predictions.csv',['vit','densenet','efficientnet'],'Image Index')),
                  ('Swin',('Nadeeen232/Chest-XRay-ML-Project/a6fab12dd39780b3e0df74e8a000642d8824f9b5','predictions/{}_test_predictions.csv',['swin','densenet','efficientnet'],'filename'))]:
    try:out[name]=modern(*args)
    except Exception as e:out[name]=dict(error=type(e).__name__+str(e)[:60])
save(54,out)
