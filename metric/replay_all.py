from jointstudy import *
from playwright.sync_api import sync_playwright
ref={(v['dataset'],v['task'],v['rival'],int(v['seed']),int(v['r'])):v for v in csv.DictReader(open('results/E106/cells.csv'))}
out=Path('results')/sys.argv[1];out.mkdir()
import time
with sync_playwright() as pw,(out/'matches.csv').open('w') as f:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=browser.new_page()
 p.set_content(Path('metric/Joint.html').read_text())
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['dataset','task','rival','seed','r','status','size','nodes','ms'])
 for name,j,X,Y in fresh(sources):
  for seed in (6901,6902,6903):
   Z,T,y,z=train_test_split(X,Y,test_size=.4,random_state=seed,stratify=Y)
   models=[HistGradientBoostingClassifier(random_state=seed),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=seed)]
   B,L,D=[m.fit(Z,y).predict_proba(T)[:,1] for m in models]
   for rival,A in [('logit',L),('tree',D)]:
    if min(B.max(),A.max())<.5:continue
    x=dict(B=B.tolist(),A=A.tolist(),y=z.tolist())
    for r in range(3):
     key=name,j,rival,seed,r
     start=time.monotonic()
     v=p.evaluate("""([x,r])=>new Promise((resolve,reject)=>{
     const url=URL.createObjectURL(new Blob([document.getElementById("source").textContent],{type:"text/javascript"}))
     const w=new Worker(url);w.onerror=reject;w.onmessage=e=>{w.terminate();URL.revokeObjectURL(url);resolve(e.data)};w.postMessage([x,r])})""",[x,r])
     ms=round((time.monotonic()-start)*1000,2)
     old=ref.pop(key)
     assert v['status'] in ('optimal','impossible') and str(v.get('size',''))==old['joint'],(key,v)
     if old['joint']:check(B,A,z,r,[i-1 for i in v['cases']])
     w.writerow([*key,v['status'],v.get('size'),v['calls'],ms]);f.flush()
 browser.close()
assert not ref and sources==json.loads(Path('results/E086/sources.json').read_text())
