from pathlib import Path
import sys,json,csv
exec(Path('transfer/fresh.py').read_text().split("src=Path('transfer/test.py')")[0])
exec(Path('gate/evaluate.py').read_text().split('rows=[]\nexample')[0])
out=Path('results/E088')
out.mkdir()
def fixed(data):
 js=Path('gate/planner.js').read_text().replace('const rate=k=>Math.floor(k*bp/10000);','const rate=k=>bp;')
 ctl=js.replace('function audit(', 'function simple(').replace('[50,25,75,10,90,0,100,35,65,45,55,30,70]', '[50,0,100]')
 return js+'\n'+ctl+'''\nconst x=JSON.parse(require("fs").readFileSync(0,"utf8")),L=Math.floor(.75*x.y.length)
 console.log(JSON.stringify([0,1,2,5].map(r=>[r,audit(x,r,L).cases,simple(x,r,L).cases])))'''
rows=[]
for name,j,X,Y in fresh(sources):
 for seed in (6901,6902,6903):
  Z,T,y,z=train_test_split(X,Y,test_size=.4,random_state=seed,stratify=Y)
  models=[HistGradientBoostingClassifier(random_state=seed),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=seed)]
  data=dict(zip('BAC',[m.fit(Z,y).predict_proba(T)[:,1].tolist() for m in models]),y=z.tolist())
  D=(rankdata(data['B'])-rankdata([data['A'],data['C']],axis=1))*2
  for r,a,b in json.loads(subprocess.check_output(['node','-e',fixed(data)],input=json.dumps(data).encode())):
   for S in [a,b]:
    if S:
     mask=np.isin(np.arange(1,len(z)+1),S)
     assert len(S)==mask.sum()<=.75*len(z) and all(passes(d.astype(int),z,mask,r) for d in D)
   assert not b or a and len(a)<=len(b)
   rows.append([name,j,seed,r,len(a or []),len(b or [])])
 print(name,j,flush=True)
with (out/'rows.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['dataset','task','seed','cap','portfolio','control']);w.writerows(rows)
assert sources==json.loads(Path('results/E086/sources.json').read_text())
for seed in [6901,6902,6903,None]:
 for scope in ['all','positive','no_wave']:
  R=[t for t in rows if (not seed or t[2]==seed) and (scope!='positive' or t[3]) and (scope!='no_wave' or t[0]!='wave')]
  M=[t for t in R if t[-1]]
  print(seed,scope,len(R),sum(t[-2]>0 for t in R),len(M),sum(t[-2] for t in M),sum(t[-1] for t in M),sorted(set(t[0] for t in M if t[-2]<t[-1])))
