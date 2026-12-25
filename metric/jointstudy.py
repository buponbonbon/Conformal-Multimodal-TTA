from pathlib import Path
from interval import plan
import random,sys,csv
exec(Path('transfer/fresh.py').read_text().split("src=Path('transfer/test.py')")[0])
exec(Path('gate/evaluate.py').read_text().split('rows=[]\nexample')[0])
code=Path('metric/study.py').read_text()
exec(code[code.index('def reference'):code.index('def separate')])
def check(B,A,y,r,S):
 mask=np.isin(np.arange(len(y)),S)
 d=(2*(rankdata(B)-rankdata(A))).astype(int)
 assert passes(d,y,mask,r)
 for u,v in [(1,4),(4,1)]:
    assert reference((B>=.5).astype(int),(A>=.5).astype(int),np.where(mask,y,-1),r,u,v)>0
def run(out,full,limit):
 rng=random.Random(10001)
 f=(Path('results')/out/'cells.csv').open('w')
 w=csv.writer(f,lineterminator='\n')
 w.writerow('dataset task rival n r status lower size calls auc f union'.split())
 for name,j,X,Y in fresh(sources):
  X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
  models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=6901)]
  scores=[m.fit(X,y).predict_proba(T)[:,1] for m in models]
  ix=list(range(len(z))) if full else rng.sample(range(len(z)),24)
  B,L,D=[v[ix] for v in scores];y=z[ix]
  for rival,A in [('logit',L),('tree',D)]:
   if min(B.max(),A.max())<.5:
    print('undefined',name,j,rival,flush=True);continue
   for r in [0,1,2]:
    args=(B.tolist(),A.tolist(),y.tolist(),r,limit)
    P=plan(*args)
    extra=[None]*3
    if P['size'] is not None:
     check(B,A,y,r,P['cases'])
     U,V=[plan(*args,m) for m in ['AUROC','F']]
     S=sorted(set(U['cases']+V['cases']))
     check(B,A,y,r,S)
     extra=[U['size'],V['size'],len(S)]
     if any(q['status']=='bounded' for q in (U,V)):extra[:2]=[None,None]
     if P['status']=='optimal':assert P['size']<=len(S)
    w.writerow([name,j,rival,len(y),r,P['status'],P.get('lower'),P['size'],P['calls'],*extra])
    f.flush()
 f.close()
 assert sources==json.loads(Path('results/E086/sources.json').read_text())
if __name__=='__main__':run(sys.argv[1],sys.argv[2]=='full',int(sys.argv[3]))
