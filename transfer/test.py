import runpy
check_negative=runpy.run_path("transfer/check_frontier.py")["check_negative"]
from pathlib import Path
import sys,random,itertools,time
out=Path('results')/sys.argv[1]
out.mkdir()
src=Path('gate/evaluate.py').read_text()
exec(src[:src.index('rows=[]\nexample')])
from sklearn.datasets import load_breast_cancer
def extra():
 X,y=load_breast_cancer(return_X_y=True)
 yield 'breast',1,X,y
 for name,path,sep in [('banknote','00267/data_banknote_authentication.txt',','),('spambase','spambase/spambase.data',','),('seeds','00236/seeds_dataset.txt',None),('glass','glass/glass.data',',')]:
  try:
   raw=urllib.request.urlopen('https://archive.ics.uci.edu/ml/machine-learning-databases/'+path,timeout=25).read()
   v=np.array([s.split(sep) for s in raw.decode().splitlines() if s.strip()],float)
   sources[name]=hashlib.sha256(raw).hexdigest()
  except Exception as e:sources[name]=str(e);continue
  for j in ([1] if len(set(v[:,-1]))==2 else np.unique(v[:,-1])):
   yield name,int(j),v[:,int(name=='glass'):-1],(v[:,-1]==j).astype(int)
rng=random.Random(8101)
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page()
 p.set_content(Path('transfer/Frontier.html').read_text())
 tests=0
 for _ in range(60):
  n=7
  x={a:[rng.randrange(4) for i in range(n)] for a in 'BAC'}
  x['y']=[0,1]+[rng.randrange(2) for i in range(n-2)]
  F=p.evaluate('x=>frontier(x)',x)
  for j,m in enumerate('AC'):
   bad=[]
   for z in range(1<<n):
    pos=[i for i in range(n) if z>>i&1]
    def count(a):return sum((x[a][i]>x[a][k])-(x[a][i]<x[a][k]) for i in pos for k in range(n) if not z>>k&1)
    if 50*(count('B')-count(m))<=len(pos)*(n-len(pos)):bad.append(z)
   ref=sum(v<<i for i,v in enumerate(x['y']))
   for mask in range(1<<n):
    r=min(((z^ref)&mask).bit_count() for z in bad)
    assert r<=F[j][mask.bit_count()]
    tests+=1
 print('toy',tests,flush=True)
 for cohort,gen in [('old',tables()),('extension',extra())]:
  for name,j,X,Y in gen:
   X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
   models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=6901)]
   data=dict(zip('BAC',[m.fit(X,y).predict_proba(T)[:,1].tolist() for m in models]),y=z.tolist())
   D=(rankdata(data['B'])-rankdata([data['A'],data['C']],axis=1))*2
   st=time.monotonic()
   res=p.evaluate('x=>render(x)',data)
   print(name,j,round(time.monotonic()-st,3),flush=True)
   for r in res:
    r["simple_exclusion"]=False
    if r["baseline"]=="unresolved":
     f=r["lower"]*r["bp"]//10000
     r["simple_exclusion"]=not all(passes(d.astype(int),z,np.ones(len(z),bool),f) for d in D)
    if r["baseline"]=="unresolved" and r["status"]=="excluded":
     check_negative(D.astype(np.int64),z,r)
    r.pop("trace",None)
    S=r.pop('cases')
    if S:
     mask=np.isin(np.arange(1,len(z)+1),S)
     assert len(S)==r['plan']==mask.sum()<=r['limit']
     assert all(passes(d.astype(int),z,mask,len(S)*r['bp']//10000) for d in D)
    rows.append(dict(cohort=cohort,dataset=name,task=j,n=len(z),**r))
 b.close()
with (out/'rows.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
(out/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
for c in ['old','extension']:
 for full in [False,True]:
  R=[r for r in rows if r['cohort']==c and (r['n']==r['limit'])==full]
  print(c,full,len(R),{k:sum(bool(r[k]) for r in R) for k in ['plan','absolute','equal','full']},'unresolved',sum(r['baseline']=='unresolved' for r in R),'unknown',sum(r['status']=='unknown' for r in R))
print(sources)
