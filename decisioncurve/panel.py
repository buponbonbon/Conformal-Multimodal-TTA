import sys
sys.path.insert(0,'metric')
from jointstudy import *
from cover import cover,F
from multiprocessing import Pool
def one(job):
 key,B,A,y,old=job
 n=len(y);r=key[-1]
 S=[]
 if old:
  d=(100*(rankdata(B)-rankdata(A))).astype(int)
  c=2*(B>=.5).astype(int)+(A>=.5).astype(int)
  data=f'{n} {r} 0 {n+1} 400000\n'+''.join(f'{i} {j} {k}\n' for i,j,k in zip(d,c,y))
  l,h,nodes,*S=map(int,subprocess.check_output(['/tmp/jointboxes','0'],input=data.encode()).split())
  assert l==h==len(S)==int(old)
  check(B,A,y,r,S)
 B,A=B.tolist(),A.tolist()
 rows=[]
 for a in (3,4):
  L=F(a,10);H=1-L
  s,peak=cover(B,A,y,r,L,H)
  z=cover(B,A,y,r,L,H,fixed=S)[0] if old and s else None
  if z:assert set(S)<=set(z) and len(z)<=len(set(S+s))
  mid=cover(B,A,y,r,F(1,2),F(1,2))[0]
  rows.append([*key,n,a,old,len(mid) if mid else None,len(s) if s else None,peak if s else None,len(z) if z else None,len(set(S+s)) if z else None])
 return rows
if __name__=='__main__':
 out=Path('results')/sys.argv[1]
 ref={(x['dataset'],x['task'],x['rival'],int(x['seed']),int(x['r'])):x['joint'] for x in csv.DictReader(open('results/E106/cells.csv'))}
 jobs=[]
 for name,j,X,Y in fresh(sources):
  for seed in (6901,6902,6903):
   Z,T,y,z=train_test_split(X,Y,test_size=.4,random_state=seed,stratify=Y)
   models=[HistGradientBoostingClassifier(random_state=seed),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=seed)]
   B,L,D=[m.fit(Z,y).predict_proba(T)[:,1] for m in models]
   for rival,A in [('logit',L),('tree',D)]:
    for r in range(3):
     key=(name,j,rival,seed,r)
     if key in ref:jobs.append((key,B,A,z,ref[key]))
 assert len(jobs)==519 and sources==json.loads(Path('results/E086/sources.json').read_text())
 with Pool(4) as pool,(out/'panel.csv').open('w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('dataset task rival seed r n left joint midpoint band peak augmented union'.split())
  for rows in pool.imap_unordered(one,jobs):w.writerows(rows);f.flush()
 for a in ('3','4'):
  R=[x for x in csv.DictReader((out/'panel.csv').open()) if x['left']==a]
  J=[x for x in R if x['augmented']]
  print(a,len(R),sum(bool(x['midpoint']) for x in R),sum(bool(x['band']) for x in R),sum(int(x['band'])>int(x['peak']) for x in R if x['band']),len(J),sum(x['joint']==x['augmented'] for x in J),[sum(int(x[k]) for x in J) for k in ('joint','augmented','union')],sorted(set(x['dataset'] for x in J if x['joint']!=x['augmented'])))
