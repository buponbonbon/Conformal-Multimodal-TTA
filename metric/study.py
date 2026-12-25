from pathlib import Path
import runpy,sys,csv,random
from fractions import Fraction
V=runpy.run_path('metric/verify.py')
exec(Path('transfer/fresh.py').read_text().split("src=Path('transfer/test.py')")[0])
exec(Path('gate/evaluate.py').read_text().split('rows=[]\nexample')[0])
# Independent count enumeration. At fixed prevalence, sort each group's coefficients anew.
def reference(B,A,s,r,u,v):
 mB=int(sum(B));mA=int(sum(A))
 T=[np.where(s==i)[0] for i in (1,0,-1)]
 P,N,F=map(len,T)
 ans=None
 for a in range(min(P,r)+1):
  for b in range(min(N,r-a)+1):
   p=P-a+b+np.arange(F+1)
   U=u*p+v*mB;W=u*p+v*mA
   # Order four coefficients explicitly for each p, allowing ties.
   val=np.zeros(len(p),dtype=np.int64)
   for S,k in zip(T,[P-a,b,np.arange(F+1)]):
    count=np.bincount(2*B[S]+A[S],minlength=4)
    cost=np.array([np.zeros_like(p),-U,W,W-U])
    order=np.argsort(cost,axis=0)
    size=count[order]
    val+=(np.take_along_axis(cost,order,axis=0)*np.clip(k-(np.cumsum(size,axis=0)-size),0,size)).sum(axis=0)
   q=int((100*(u+v)*val-U*W).min())
   ans=q if ans is None else min(ans,q)
 return ans
def separate(b,s,r,u,v,maximum):
 # First set every free bit to match or oppose prediction. Then enumerate destructive or corrective edits.
 y=np.where(s==-1,b if maximum else 1-b,s)
 i=int(b@y);p=int(y.sum());m=int(b.sum())
 inc=1 if maximum else -1
 k=int(((b==1)&(s==(0 if maximum else 1))).sum())
 l=int(((b==0)&(s==(1 if maximum else 0))).sum())
 return (max if maximum else min)(Fraction((u+v)*(i+inc*a),u*(p+inc*(a-c))+v*m) for a in range(min(k,r)+1) for c in range(min(l,r-a)+1))
out=Path('results/E095')
rng=random.Random(9501)
with (out/'cells.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('name task rival n pct r u v slack joint separate'.split())
 for name,j,X,Y in fresh(sources):
  X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
  models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),DecisionTreeClassifier(max_depth=3,random_state=6901)]
  B,L,D=[(m.fit(X,y).predict_proba(T)[:,1]>=.5).astype(int) for m in models]
  order=rng.sample(range(len(z)),len(z))
  for rival,A in [('logit',L),('tree',D)]:
   if not B.any() or not A.any():
    print('undefined',name,j,rival,flush=True);continue
   for pct in [75,90,100]:
    s=z.copy();s[order[len(z)*pct//100:]]=-1
    C=V['compress'](B.tolist(),A.tolist(),s.tolist())
    for r in (0,1,2):
     paths=set(V['candidates'](C,r))
     for u,v in ((1,4),(1,1),(4,1)):
      q=V['slack'](paths,u,v)
      ref=reference(B,A,s,r,u,v)
      assert ref==q,(name,j,r,pct,q,ref)
      sep=separate(B,s,r,u,v,False)-separate(A,s,r,u,v,True)>Fraction(1,100)
      assert not sep or q>0
      w.writerow([name,j,rival,len(z),pct,r,u,v,q,int(q>0),int(sep)])
  f.flush()
assert sources==json.loads(Path('results/E086/sources.json').read_text())
t=list(csv.DictReader((out/'cells.csv').open()))
for tag in ['all','partial_positive','full','F1']:
 R=[x for x in t if {'all':True,'partial_positive':x['pct']!='100' and x['r']!='0','full':x['pct']=='100','F1':x['u']==x['v']}[tag]]
 print(tag,len(R),sum(int(x['joint']) for x in R),sum(int(x['separate']) for x in R),sorted({x['name'] for x in R if x['joint']!=x['separate']}))
