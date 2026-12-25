from jointstudy import *
import random,sys
from multiprocessing import Pool
def search(job):
 tag,B,A,y,r,l,h=job
 d=(100*(rankdata(B)-rankdata(A))).astype(int)
 c=2*(B>=.5).astype(int)+(A>=.5).astype(int)
 data=f'{len(y)} {r} {l} {h} 400000\n'+''.join(f'{i} {j} {k}\n' for i,j,k in zip(d,c,y))
 low,high,calls,*S=map(int,subprocess.check_output(['/tmp/jointboxes'],input=data.encode()).split())
 if high<h:
  assert len(S)==high
  check(B,A,y,r,S)
 return [*tag,r,low,high,calls]
if __name__=='__main__':
 rng=random.Random(9901)
 ref=json.loads(Path('results/E099/toy.json').read_text())
 for j in range(90):
  B=np.array([1]+[rng.randrange(5)/4 for _ in range(7)])
  A=np.array([rng.randrange(5)/4 for _ in range(7)]+[1])
  y=np.array([rng.randrange(2) for _ in range(8)] if j%2 else [int(v>=.5) for v in B])
  for r in range(3):
   v=search(([],B,A,y,r,0,9))
   assert v[1]==v[2]==(ref[j*3+r][2] or 9),v
 print('270 matched',flush=True)
 old={(x['dataset'],x['task'],x['rival']):[] for x in csv.DictReader(open('results/E104/cells.csv'))}
 for row in csv.DictReader(open('results/E104/cells.csv')):
  if row['status']=='bounded':old[row['dataset'],row['task'],row['rival']].append(row)
 jobs=[]
 for name,j,X,Y in fresh(sources):
  if not any(old.get((name,str(j),ctrl)) for ctrl in ('logit','tree')):continue
  X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
  models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=6901)]
  B,L,D=[m.fit(X,y).predict_proba(T)[:,1] for m in models]
  for ctrl,A in [('logit',L),('tree',D)]:
   for v in old.get((name,str(j),ctrl),[]):
    jobs.append(([name,j,ctrl],B,A,z,int(v['r']),int(v['lower']),int(v['size'])))
 assert len(jobs)==10 and sources==json.loads(Path('results/E086/sources.json').read_text())
 with Pool(4) as pool,open('results/'+sys.argv[1]+'/boxes.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['dataset','task','rival','r','lower','size','nodes'])
  for row in pool.imap_unordered(search,jobs):print(row,flush=True);w.writerow(row);f.flush()
