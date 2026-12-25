from jointstudy import *
import random
from multiprocessing import Pool
def tie(B,A,y,r,lo,hi,a,f):
 d=(100*(rankdata(B)-rankdata(A))).astype(int)
 c=2*(B>=.5).astype(int)+(A>=.5).astype(int)
 data=f'{len(y)} {r} {lo} {hi} 150000\n'+''.join(f'{i} {j} {k}\n' for i,j,k in zip(d,c,y))
 ans=subprocess.check_output(['/tmp/jointboxes','3',str(a),str(f)],input=data.encode())
 l,h,nodes,*S=map(int,ans.split())
 if h<hi:
  assert len(S)==h
  check(B,A,y,r,S)
 return l,h,nodes
def toy():
 rng=random.Random(10701);valid=0
 for _ in range(45):
  B=np.array([1]+[rng.randrange(5)/4 for _ in range(7)])
  A=np.array([rng.randrange(5)/4 for _ in range(7)]+[1])
  y=(B>=.5).astype(int)
  d=(2*(rankdata(B)-rankdata(A))).astype(int)
  for r in (0,1):
   bad=[[],[]]
   for m in range(256):
    z=np.array([(m>>i)&1 for i in range(8)])
    diff=sum(1<<i for i in range(8) if z[i]!=y[i])
    if 50*(d@z)<=z.sum()*(8-z.sum()):bad[0].append(diff)
    if any(reference((B>=.5).astype(int),(A>=.5).astype(int),z,0,u,v)<=0 for u,v in ((1,4),(4,1))):bad[1].append(diff)
   L=[[j for j in range(256) if all((j&t).bit_count()>r for t in w)] for w in bad]
   if not all(L):continue
   a,f=[min(t.bit_count() for t in s) for s in L]
   expect=min((i|j).bit_count() for i in L[0] if i.bit_count()==a for j in L[1] if j.bit_count()==f)
   l,h,_=tie(B,A,y,r,max(a,f),8,a,f)
   assert l==h==expect
   valid+=1
 print('toy',valid,flush=True)
def one(job):
 tag,B,A,y,row=job
 lo,hi,a,f=[int(row[k]) for k in ('joint','union','auc','f')]
 l,h,nodes=tie(B,A,y,int(row['r']),lo,hi,a,f)
 return [*tag,row['r'],lo,hi,l,h,nodes]
if __name__=='__main__':
 toy()
 old=list(csv.DictReader(open('results/E106/cells.csv')))
 jobs=[]
 for name,j,X,Y in fresh(sources):
  for seed in [6901,6902,6903]:
   wanted=[v for v in old if v['joint'] and (v['dataset'],v['task'],int(v['seed']))==(name,str(j),seed)]
   if not wanted:continue
   Z,T,y,z=train_test_split(X,Y,test_size=.4,random_state=seed,stratify=Y)
   models=[HistGradientBoostingClassifier(random_state=seed),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=seed)]
   B,L,D=[m.fit(Z,y).predict_proba(T)[:,1] for m in models]
   for v in wanted:jobs.append(([seed,name,j,v['rival']],B,L if v['rival']=='logit' else D,z,v))
 assert len(jobs)==155 and sources==json.loads(Path('results/E086/sources.json').read_text())
 with Pool(4) as pool,open('results/'+sys.argv[1]+'/ties.csv','w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('seed dataset task rival r joint naive lower upper nodes'.split())
  for a in pool.imap_unordered(one,jobs):w.writerow(a);f.flush()
