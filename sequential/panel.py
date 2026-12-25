from pathlib import Path
import random,sys,itertools
from functools import lru_cache
exec(Path('transfer/fresh.py').read_text().split("src=Path('transfer/test.py')")[0])
exec(Path('gate/evaluate.py').read_text().split('rows=[]\nexample')[0])
rng=random.Random(9201)
bits=np.array([[i>>j&1 for j in range(7)] for i in range(128)])
masks=[m for m in range(128) if m.bit_count()==4]
def opt(f,h,p,z):
 weights=np.prod(np.where(bits,p,1-p),axis=1)
 good={}
 for m in masks:
  bad={i&m for i in range(128) if not f[i]}
  good[m]=np.array([i&m not in bad for i in range(128)])
 # h need not imply early success when three bits are free.
 best=max(masks,key=lambda m:weights[good[m]|h].sum())
 actions={}
 @lru_cache(None)
 def dp(m,x):
  if m in good:
   ids=(np.arange(128)&m)==x
   return weights[ids&(good[m]|h)].sum()
  val,i=max((dp(m|1<<i,x)+dp(m|1<<i,x|1<<i),-i) for i in range(7) if not m>>i&1)
  actions[m,x]=-i
  return val
 value=dp(0,0)
 win=[]
 for i in range(128):
  m=0
  while m not in good:m|=1<<actions[m,i&m]
  assert good[m][i]==all(f[j] for j in range(128) if j&m==i&m)
  win.append(good[m][i] or h[i])
 fixed=good[best]|h
 assert abs(weights[win].sum()-value)<1e-9 and value+1e-9>=weights[fixed].sum()
 return [weights[h].sum(),weights[fixed].sum(),value,int(fixed[z]),int(win[z])]
def trial(y,s):
 n=len(y);N=n-7
 r=2*rankdata(s,axis=1)
 d=(50*(r[0]-r[1:])).astype(int)
 Z=np.c_[np.tile(y[:N],(128,1)),bits]
 a=Z.sum(1)
 base=Z@d.T
 F=(base-a[:,None]*(n-a[:,None])).min(axis=1)>0
 b=a[:,None]+1-2*Z
 H=F.copy()
 for j in range(2):H&=(base[:,j,None]+(1-2*Z)*d[j]-b*(n-b)).min(axis=1)>0
 # Direct pairwise checks, including flips among fixed answers.
 P=np.sign(s[:,:,None]-s[:,None,:])
 w=(50*(P[0]-P[1:]).sum(axis=2)).astype(int)
 assert np.array_equal(w,d)
 # Any prefix safe under fixed cap 1 is contained in H, by nesting.
 for m in masks:
  bad={i&m for i in range(128) if not H[i]}
  assert all(H[i] or i&m in bad for i in range(128))
 z=sum(int(a)<<j for j,a in enumerate(y[N:]))
 return [*opt(F,H,np.full(7,.5),z)[:3],*opt(F,H,np.clip(s[:,N:].mean(0),.1,.9),z)]
out=Path('results/E092')
with (out/'panels.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('dataset task repeat uniform_full uniform_fixed uniform_adaptive score_full score_fixed score_adaptive replay_fixed replay_adaptive'.split())
 for name,j,X,Y in fresh(sources):
  X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
  models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=6901)]
  s=np.array([m.fit(X,y).predict_proba(T)[:,1] for m in models])
  for rep in range(20):
   ix=rng.sample(range(len(z)),52)
   w.writerow([name,j,rep,*trial(z[ix],s[:,ix])])
  f.flush();print(name,j,flush=True)
assert sources==json.loads(Path('results/E086/sources.json').read_text())
