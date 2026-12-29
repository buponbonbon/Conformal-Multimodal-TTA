# RUN 436 Frozen RQ6 holdout test on 12 new candidate tasks and 190 model pairs.
import sys,io,hashlib,urllib.request,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier
sys.path.insert(0,'v8')
import blind
from portfolio import contrasts
from joint12 import solve,cuts,scan
from count13 import count13
import itertools
specs="""fivethirtyeight/bechdel binary imdb,title,test,clean_test,code,period_code,decade_code
pscl/bioChemists mar -
mlmRev/Contraception use woman
Stat2Data/MathPlacement CourseSuccess Student,Grade,RecTaken,TooHigh,TooLow
modeldata/credit_data Status -
AER/RecreationDemand ski -
modeldata/mlc_churn churn -
modeldata/cat_adoption event time
openintro/satgpa sex -
stevedata/anes_vote84 vote uid
insuranceData/AutoBi ATTORNEY CASENUM
carData/WVS poverty -""".splitlines()
def fetch(spec):
    name,t,drop=spec.split()
    try:
        raw=urllib.request.urlopen('https://vincentarelbundock.github.io/Rdatasets/csv/'+name+'.csv',timeout=14).read()
        df=pd.read_csv(io.BytesIO(raw),index_col=0).dropna(subset=[t])
        if drop!='-':df=df.drop(columns=drop.split(','))
        df=df.drop(columns=[k for k in df if k.lower() in ['id','pid','case','name','index','row','number','obsno']]).drop_duplicates()
        y=pd.factorize(df.pop(t),sort=True)[0]
        if len(y)<400 or set(y)!={0,1} or min(np.bincount(y))<25:raise ValueError('size or class gate')
        assert len(df.columns)>1
        for col in df:
            codes=pd.factorize(df[col])[0]
            assert not (np.array_equal(codes,y) or np.array_equal(codes,1-y)),col
        tr,te=train_test_split(np.arange(len(y)),test_size=256,random_state=391,stratify=y)
        for col in df.select_dtypes(exclude='number'):
            df[col]=pd.Categorical(df[col],categories=df[col].iloc[tr].dropna().unique()).codes
        x=df.fillna(df.iloc[tr].median()).fillna(0).to_numpy(float)
        scores=[]
        for i in range(10):
            for cls in [RandomForestClassifier,ExtraTreesClassifier]:
                m=cls(n_estimators=32,max_depth=4+i%5,random_state=3910+i,n_jobs=1)
                scores.append(m.fit(x[tr],y[tr]).predict_proba(x[te])[:,1])
        s=np.asarray(scores)
        return name,hashlib.sha256(raw).hexdigest(),contrasts(s,list(itertools.combinations(range(20),2))),y[te],(s>.5).mean(0),list(df)
    except Exception as exc:return name,str(exc).replace('\n',' ')[:90].strip()
out=Path('results/E'+sys.argv[1])
bs=[32,64,128,192]
rows=[]
with ThreadPoolExecutor(3) as pool:
    for item in pool.map(fetch,specs):
        print(*item[:2])
        if len(item)==2:continue
        name,sha,d,y,_,cols=item
        print('predictors',cols)
        parts=np.array_split(d,10)
        for seed in [436,437,438]:
            rng=np.random.default_rng(seed)
            o=np.zeros(len(y),int);o[rng.permutation(len(y))[:179]]=1
            c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
            order=np.argsort(-abs(d).sum(0)/c,kind='stable')
            for e,r in [(1,0),(3,1)]:
                masks=np.hstack([solve(p,y,o,c,e,r,bs)[0] for p in parts])
                data=cuts(d,y,o,c,e,r)
                for mask,b in zip(masks,bs):
                    unit,best=count13(data,mask,b)
                    s=o.copy();s[order[c[order].cumsum()<=b]]+=1
                    l,h=np.hstack([scan(p,y,s,e,r) for p in parts])
                    assert np.array_equal([l,h],blind.bounds(d,y,s,e,r))
                    lo=int(((l>0)|(h<=0)).sum())
                    assert lo<=best<=unit<=mask.sum()<=190
                    rows.append([name,seed,e,r,b,lo,int(mask.sum()),unit,best])
x=pd.DataFrame(rows,columns='source seed e r budget feasible individual unit full'.split())
x.to_csv(out/'cells.csv',index=False)
x['gain']=x.individual-x.full
x['strict']=x.gain>0
x['first']=x.unit<x.individual
g=x.groupby('source')[['strict','first','gain']].sum()
g.to_csv(out/'sources.csv')
n=len(g)
assert n>0 and len(x)==24*n
passed=n>=8 and x.strict.mean()>=.1 and sum(g.strict>=3)*2>=n
print('PASS' if passed else 'HOLD',n,'tables',sum(g.strict>=3),'meet gate',x.strict.sum(),'of',len(x),'tightened, first',x['first'].sum(),'gain',x.gain.sum())
