from tighten import tighten
from jointstudy import *
def one(t):
 name,j,ctrl,B,A,y,r=t
 if min(B.max(),A.max())<.5:return
 args=B.tolist(),A.tolist(),y.tolist(),r
 q=plan(*args,900)
 if not q['size']:return [name,j,ctrl,r,'impossible','','','']
 l,S=tighten(*args,q) if q['status']=='bounded' else (q['lower'],q['cases'])
 check(B,A,y,r,S)
 return [name,j,ctrl,r,'optimal' if l==len(S) else 'bounded',l,len(S),q['size']]
if __name__=='__main__':
 from multiprocessing import Pool
 jobs=[]
 for name,j,X,Y in fresh(sources):
  X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
  models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=6901)]
  B,L,D=[m.fit(X,y).predict_proba(T)[:,1] for m in models]
  jobs.extend((name,j,ctrl,B,A,z,r) for ctrl,A in [('logit',L),('tree',D)] for r in range(3))
 assert sources==json.loads(Path('results/E086/sources.json').read_text())
 old=list(csv.DictReader(open('results/E101/cells.csv')))
 with Pool(4) as pool,open('results/E104/cells.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('dataset task rival r status lower size original'.split())
  for item in pool.imap_unordered(one,jobs):
   if item:
    row=next(k for k in old if [k['dataset'],k['task'],k['rival'],k['r']]==list(map(str,item[:4])))
    assert row['size']==str(item[-1])
    w.writerow(item);f.flush()
