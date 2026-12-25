from jointstudy import *
from multiprocessing import Pool
def row(job):
 label,B,A,y,r=job
 d=(100*(rankdata(B)-rankdata(A))).astype(int)
 c=2*(B>=.5).astype(int)+(A>=.5).astype(int)
 n=len(y)
 data=f'{n} {r} 0 {n+1} 400000\n'+''.join(f'{i} {j} {k}\n' for i,j,k in zip(d,c,y))
 def run(mode):
  l,h,nodes,*S=map(int,subprocess.check_output(['/tmp/jointboxes',str(mode)],input=data.encode()).split())
  assert l==h and (h==n+1 or len(set(S))==h)
  return S,nodes
 S,nodes=run(0)
 if not S:
  full=np.ones(n,bool)
  assert not (passes((d//50).astype(int),y,full,r) and all(reference((B>=.5).astype(int),(A>=.5).astype(int),y,r,u,v)>0 for u,v in [(1,4),(4,1)]))
  return [*label,r,n,nodes,None,None,None,None]
 U,_=run(1);F,_=run(2)
 assert passes((d//50).astype(int),y,np.isin(np.arange(n),U),r)
 assert all(reference((B>=.5).astype(int),(A>=.5).astype(int),np.where(np.isin(np.arange(n),F),y,-1),r,u,v)>0 for u,v in [(1,4),(4,1)])
 check(B,A,y,r,S)
 assert max(len(U),len(F))<=len(S)<=len(set(U+F))
 return [*label,r,n,nodes,len(S),len(U),len(F),len(set(U+F))]
if __name__=='__main__':
 jobs=[]
 for name,j,X,Y in fresh(sources):
  for seed in [6901,6902,6903]:
   Z,T,y,z=train_test_split(X,Y,test_size=.4,random_state=seed,stratify=Y)
   models=[HistGradientBoostingClassifier(random_state=seed),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=seed)]
   B,L,D=[m.fit(Z,y).predict_proba(T)[:,1] for m in models]
   for ctrl,A in [('logit',L),('tree',D)]:
    if min(B.max(),A.max())<.5:print('skip',seed,name,j,ctrl,flush=True);continue
    jobs.extend(([seed,name,j,ctrl],B,A,z,r) for r in range(3))
 assert sources==json.loads(Path('results/E086/sources.json').read_text())
 ref={}
 for file in ['E104/cells','E105/boxes']:
  for v in csv.DictReader(open('results/'+file+'.csv')):
   ref[v['dataset'],v['task'],v['rival'],int(v['r'])]=int(v['size']) if v['size'] else None
 with Pool(4) as pool,open('results/'+sys.argv[1]+'/cells.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('seed dataset task rival r n nodes joint auc f union'.split())
  for a in pool.imap_unordered(row,jobs):
   if a[0]==6901:assert ref[tuple(a[1:5])]==a[7],a
   w.writerow(a);f.flush()
 print('completed',len(jobs),flush=True)
