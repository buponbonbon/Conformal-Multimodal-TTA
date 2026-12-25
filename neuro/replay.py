import sys,csv,hashlib,io,urllib.request as u
from pathlib import Path
from oracle import audit,brute
src=Path('neuro/pilot.py').read_text()
exec(src[:src.index("with (out/")])
def fresh():
 for name,path,pos in [('seeds','seeds/seeds_dataset.txt',1),('heart','statlog/heart/heart.dat',2),('banknote','banknote_authentication/data_banknote_authentication.txt',1)]:
    url='https://archive.ics.uci.edu/ml/machine-learning-databases/'+path
    import zipfile
    url='https://archive.ics.uci.edu/static/public/'+dict(seeds='236/seeds',heart='145/statlog+heart',banknote='267/banknote+authentication')[name]+'.zip'
    with zipfile.ZipFile(io.BytesIO(u.urlopen(url,timeout=25).read())) as zipf:
        raw=zipf.read(next(f for f in zipf.namelist() if f.endswith(path.split('/')[-1])))
    (out/(name+'.sha256')).write_text(hashlib.sha256(raw).hexdigest()+'  '+url+'\n')
    a=np.loadtxt(io.BytesIO(raw),delimiter=',' if name=='banknote' else None)
    yield name,a[:,:-1],(a[:,-1]==pos).astype(int)
def final(B,A,y,r):
    # direct pairwise counts for every admissible flip of the full observed table
    Z=np.vstack([y,y^np.eye(len(y),dtype=int)]) if r else y[None,:]
    def count(x):return ((Z@(2*(x[:,None]>x)+(x[:,None]==x)))*(1-Z)).sum(1)
    p=Z.sum(1)
    ok=50*(count(B)-count(A))>p*(len(y)-p)
    for q in [.25,4]:
        def f(x):return (1+q)*(Z@(x>=.5))/(q*p+(x>=.5).sum())
        ok &= f(B)-f(A)>.01000000001
    return bool(ok.all())
def first(call,y,order,r,separate):
    s=np.full(len(y),-1,dtype='i')
    for k in range(len(y)+1):
        bits=call(s,r)
        if bits&8:return k,True
        if (bits&3!=3 if separate else not bits&4):return k,False
        if k<len(y):s[order[k]]=y[order[k]]
    raise AssertionError
pilot=sys.argv[1]=='124'
start=11801 if pilot else 12301
with (out/'cells.csv').open('w') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow('data seed rival cap order n decision joint separate'.split())
 for name,X,Y in (sources() if pilot else fresh()):
  for seed in range(start,start+3):
   x,t,z,y=train_test_split(X,Y,stratify=Y,test_size=.3,random_state=seed)
   sc=StandardScaler().fit(x)
   models=[MLPClassifier(hidden_layer_sizes=h,solver='lbfgs',max_iter=2000,random_state=seed) for h in [(32,16),(8,)]]
   models.append(DecisionTreeClassifier(max_depth=2,random_state=seed))
   y=y[:64]
   B,L,T=[m.fit(sc.transform(x),z).predict_proba(sc.transform(t[:64]))[:,1] for m in models]
   for rival,A in [('mlp',L),('tree',T)]:
    call=audit(B,A)
    orders={'primary':np.lexsort((-abs(rankdata(B)-rankdata(A)),((B>=.5)==(A>=.5)).astype(int))),'score':np.argsort(-abs(B-A),kind='stable'),'random':np.random.default_rng(seed).permutation(len(y))}
    for r in [0,1]:
     target=final(B,A,y,r)
     for tag,order in orders.items():
      j,b=first(call,y,order,r,False)
      s,a=first(call,y,order,r,True)
      assert a==b==target and j<=s
      w.writerow([name,seed,rival,r,tag,len(y),'CERTIFY' if b else 'STOP',j,s])
      file.flush()
