import csv,time,sys,sklearn, numpy as np
from pathlib import Path
from scipy.stats import rankdata
from sklearn import datasets
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
sys.path.insert(0,'metric')
from interval import plan
if len(sys.argv)>1:from solver import plan
code=Path('metric/study.py').read_text()
exec(code[code.index('def reference'):code.index('def separate')])
def check(S):
    s=np.where(np.isin(np.arange(n),S),y,-1)
    d=(2*(rankdata(B)-rankdata(A))).astype(int)
    p0=int((s==1).sum())
    k=np.arange((s==-1).sum()+1)
    free=np.r_[0,np.cumsum(np.sort(d[s==-1]))]
    base=d[s==1].sum()
    edits=[(0,0)]
    if r:
        edits.extend((1-2*int(s[i]),(1-2*int(s[i]))*d[i]) for i in np.where(s!=-1)[0])
    for delta,cost in edits:
        p=p0+k+delta
        if np.any(100*(base+cost+free)<=2*p*(n-p)):return False
    return all(reference((B>=.5).astype(int),(A>=.5).astype(int),s,r,u,v)>0 for u,v in [(1,4),(4,1)])
out=Path('results')/('E'+sys.argv[1] if len(sys.argv)>1 else 'E118')
extra=out.name not in ['E118','E119']
def sources():
 for name in ['breast_cancer','wine','digits']:
  X,Y=getattr(datasets,'load_'+name)(return_X_y=True)
  yield name,X,(Y==0).astype(int) if name=='breast_cancer' else Y%2
 if extra:
  import urllib.request,hashlib,io
  for name,path,pos in [('australian','australian/australian.dat',1),('german','german/german.data-numeric',2)]:
   url='https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/'+path
   raw=urllib.request.urlopen(url,timeout=25).read()
   (out/(name+'.sha256')).write_text(hashlib.sha256(raw).hexdigest()+'  '+url+'\n')
   a=np.loadtxt(io.BytesIO(raw))
   yield name,a[:,:-1],(a[:,-1]==pos).astype(int)
with (out/'cells.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('sklearn data seed rival n r status size lower calls seconds disagreement random20 union separate_exact'.split()+(['best_union'] if extra else []))
 for name,X,Y in sources():
  for seed in range(11801,11804):
   x,t,z,y=train_test_split(X,Y,stratify=Y,test_size=.3,random_state=seed)
   sc=StandardScaler().fit(x)
   n=len(y)
   models=[MLPClassifier(hidden_layer_sizes=h,solver='lbfgs',max_iter=2000,random_state=seed) for h in [(32,16),(8,)]]
   models.append(DecisionTreeClassifier(max_depth=2,random_state=seed))
   B,L,T=[m.fit(sc.transform(x),z).predict_proba(sc.transform(t))[:,1] for m in models]
   for rival,A in [('mlp',L),('tree',T)]:
    for r in [0,1]:
     args=B.tolist(),A.tolist(),y.tolist(),r,400000 if len(sys.argv)>1 else 3000
     start=time.perf_counter()
     P=plan(*args)
     elapsed=time.perf_counter()-start
     if P["status"]!="unresolved":assert check(range(n))==(P['size'] is not None)
     ctrl=[None]*4
     if P['size'] is not None:
      assert check(P['cases'])
      m=P['size']
      rng=np.random.default_rng(seed)
      U,V=[plan(*args,mode) for mode in ['AUROC','F']]
      union=sorted(set(U['cases']+V['cases']))
      assert check(union)
      ctrl=[int(check(np.argsort(-abs(B-A),kind='stable')[:m])),sum(check(rng.permutation(n)[:m]) for _ in range(20)),len(union),int(U['status']==V['status']=='optimal')]
     if extra:
      best=None
      if P['size'] is not None:
       assert ctrl[-1]
       Q=plan(*args,targets=(U['size'],V['size']))
       assert Q['status']=='optimal' and check(Q['cases'])
       best=Q['size']
       assert P['size']<=best<=len(union)
      ctrl.append(best)
     w.writerow([sklearn.__version__,name,seed,rival,n,r,P['status'],P['size'],P.get('lower'),P['calls'],round(elapsed,5),*ctrl])
     f.flush()
