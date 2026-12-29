# RUN 422 Locked external price stress on new tables against purchase-first.
import sys,io,hashlib,urllib.request,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier
sys.path.insert(0,'v8')
import blind
from portfolio import contrasts
specs="""DAAG/headInjury clinically.important.brain.injury high.risk
DAAG/mifem outcome -
COUNT/azpro procedure -
Ecdat/Computers premium -
mosaicData/HELPrct homeless id
mosaicData/SaratogaHouses centralAir -
causaldata/close_college nearc4 -
carData/CES11 urban id
carData/BEPS gender -
openintro/births14 habit -
openintro/acs12 married -""".splitlines()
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
        return name,hashlib.sha256(raw).hexdigest(),contrasts(s,[(2*i,2*i+1) for i in range(10)]),y[te],(s>.5).mean(0),list(df)
    except Exception as exc:return name,str(exc).replace('\n',' ')[:90].strip()
scan=blind.compile_scan()
budgets=[0,32,64,128,192,256,384]
arms=blind.arms+['vote']
def path(arm,d,y,o,c,e,r,random,vote):
    s=o.copy();order=[]
    allowed=np.where(o==1,arm!='buy',arm!='review')
    while allowed.any():
        mask=s>0
        def decide(x):
            visible=np.where(mask,x,-1)
            l,h=scan(d,np.maximum(visible,0),s,e,r)
            live=(l<=0)&(h>0)
            if arm=='vote':
                check=blind.rank('review',d,visible,s,c,e,r,random,live)
                return np.where(mask,check,check.max()+1+vote/c)
            return blind.rank(arm,d,visible,s,c,e,r,random,live)
        w=decide(y)
        assert np.array_equal(w,decide(np.where(mask,y,1-y)))
        ids=np.argsort(-w,kind='stable')
        ids=ids[allowed[ids]]
        if arm not in ('random','cheap','static'):ids=ids[:4]
        order.extend(ids);allowed[ids]=False;s[ids]+=1
        if c[order].sum()>budgets[-1]:break
    return np.asarray(order)
out=Path('results/E'+sys.argv[1])
rows=[]
with ThreadPoolExecutor(3) as pool:
    for item in pool.map(fetch,specs):
        print(*item[:2])
        if len(item)==2:continue
        name,sha,d,y,p,cols=item
        print('predictors',cols)
        o=np.zeros(len(y),int);o[np.random.default_rng(422).permutation(len(y))[:179]]=1
        for buy,review in [(2,2),(4,1),(1,4)]:
            c=np.where(o,review,buy)
            for e,r in [(1,0),(1,1),(3,0),(3,1)]:
                for arm in ('adaptive','first'):
                    ids=path(arm,d,y,o,c,e,r,None,None)
                    assert len(ids)==len(set(ids))
                    for b in budgets:
                        chosen=ids[c[ids].cumsum()<=b]
                        s=o.copy();s[chosen]+=1
                        l,h=scan(d,y,s,e,r)
                        assert np.array_equal([l,h],blind.bounds(d,y,s,e,r))
                        rows.append([name,buy,review,e,r,arm,b,((l>0)|(h<=0)).sum()])
x=pd.DataFrame(rows,columns='source buy review e r arm budget count'.split())
x.to_csv(out/'stress.csv',index=False)
n=x.source.nunique()
assert n>=8 and len(x)==n*168
g=x.groupby(['buy','review','e','r','source','arm'])['count'].sum().unstack()
stats=[]
for k,a in g.groupby(level=[0,1,2,3]):
    diff=(a.adaptive-a['first']).values
    lo,hi=np.quantile(np.random.default_rng(422).choice(diff,(20000,n)).mean(1),[.025/9,1-.025/9])
    stats.append([*k,diff.mean(),lo,hi,sum(diff>0),sum(diff==0),sum(diff<0)])
t=pd.DataFrame(stats,columns='buy review e r delta low high wins ties losses'.split())
t.to_csv(out/'stats.csv',index=False)
hits=sum((t.e>t.r)&(t.low>0))
print('PASS' if hits==9 else 'HOLD',hits,'of 9 adjusted contrasts',n,'tables',len(x),'checks')
