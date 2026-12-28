# RUN 391b Prevent target proxies, identical hashes, arms and thresholds.
# RUN 391 Locked independent-table transfer. Match rates, batch and budgets. Require eight usable sources and 24 positive adjusted lower bounds for superiority.
import sys,io,hashlib,urllib.request,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np,pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier
sys.path.insert(0,'v8')
import blind
from portfolio import contrasts
specs="""wooldridge/wage1 female -
wooldridge/bwght male -
wooldridge/loanapp approve action,reject,review
wooldridge/smoke restaurn -
wooldridge/401ksubs e401k p401k
wooldridge/attend frosh soph
wooldridge/beauty female -
wooldridge/catholic cathhs -
wooldridge/crime1 pcnv -
wooldridge/engin male -
wooldridge/fertil2 electric -
wooldridge/gpa2 female -
wooldridge/hprice2 chas -
wooldridge/htv abil -
wooldridge/injury male -
wooldridge/jtrain2 train mostrn,re78,unem78,lre78
wooldridge/mathpnl lunch -
wooldridge/meap01 michigan -
wooldridge/nbasal allstar -
wooldridge/nyse return -
wooldridge/prison year -
wooldridge/recid cens durat,ldurat,follow
wooldridge/twoyear female -
wooldridge/vote1 democA -
wooldridge/volat price -
wooldridge/wage2 married -
wooldridge/workers female -
openintro/loans_full_schema application_type -
openintro/yrbss gender -
openintro/ames Central.Air PID,Order
openintro/nhanes Gender ID
openintro/gss2010 sex -
openintro/absenteeism sex -
openintro/ncbirths gender -
openintro/teacher male -
AER/HealthInsurance insurance -
AER/USInvest investment -
AER/Medicaid1986 access -
AER/ProgramEffectiveness program -
AER/NMES1988 gender -
AER/ResumeNames call -
AER/SmokeBan ban -
AER/DoctorVisits gender -""".splitlines()
hashes={t.split()[0]:t.split()[1] for t in Path('results/E391/log.txt').read_text().splitlines() if t.startswith('wooldridge/') and len(t.split()[1])==64}
assert len(hashes)==12
specs=[x for x in specs if x.split()[0] in hashes]
def fetch(spec):
    name,t,drop=spec.split()
    try:
        raw=urllib.request.urlopen('https://vincentarelbundock.github.io/Rdatasets/csv/'+name+'.csv',timeout=14).read()
        df=pd.read_csv(io.BytesIO(raw),index_col=0).dropna(subset=[t])
        if drop!='-':df=df.drop(columns=drop.split(','))
        df=df.drop(columns=[k for k in df if k.lower() in ['id','pid','case','name','index','row','number','obsno']]).drop_duplicates()
        y=pd.factorize(df.pop(t),sort=True)[0]
        if len(y)<400 or set(y)!={0,1} or min(np.bincount(y))<25:raise ValueError('size or class gate')
        assert hashlib.sha256(raw).hexdigest()==hashes[name]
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
def worker(task,initial=179):
    name,d,y,seed,vote=task
    gen=np.random.default_rng(seed)
    o=np.zeros(len(y),int);o[gen.permutation(len(y))[:initial]]=1
    c=np.where(o,gen.integers(1,4,len(y)),gen.integers(2,6,len(y)))
    random=gen.random(len(y));rows=[]
    for e in [1,3]:
        for r in [0,1]:
            cache={}
            for arm in arms:
                idx=path(arm,d,y,o,c,e,r,random,vote)
                assert len(set(idx))==len(idx)
                prev=-1
                for b in budgets:
                    ids=idx[c[idx].cumsum()<=b]
                    s=o.copy();s[ids]+=1
                    key=s.tobytes()
                    if key not in cache:
                        a=scan(d,y,s,e,r)
                        assert np.array_equal(a,blind.bounds(d,y,s,e,r))
                        cache[key]=int(((a[0]>0)|(a[1]<=0)).sum())
                    v=cache[key];fee=c[ids].sum()
                    assert fee<=b and v>=prev
                    prev=v
                    rows.append([name,seed,e,r,b,arm,v,fee,len(ids),o[ids].sum()])
    return rows
out=Path('results/E'+sys.argv[1]);rows=[];names=[]
with ThreadPoolExecutor(5) as pool:
    for x in pool.map(fetch,specs):
        print(*x[:2])
        if len(x)==2:continue
        name,sha,d,y,p,cols=x
        print('predictors',cols)
        vote=-sum(t*np.log2(t.clip(1e-12)) for t in (p,1-p))
        for seed in (391,392,393):rows.extend(worker((name,d,y,seed,vote)))
        names.append(name)
        if len(names)==12:break
print('coverage',len(names))
df=pd.DataFrame(rows,columns='source seed e r budget arm value fee actions reviews'.split())
df.to_csv(out/'blind.csv',index=False)
assert len(names)==12 and len(df)==len(names)*756 and names
g=df.pivot(index=['source','seed','e','r','budget'],columns='arm',values='value').groupby(level=[0,1,2,3]).sum().groupby(level=[2,3,0]).mean()
g.to_csv(out/'sources.csv')
stats=[];hits=0
for (e,r),a in g.groupby(level=[0,1]):
    draws=np.random.default_rng(391).integers(len(a),size=(20000,len(a)))
    for key in arms[1:]:
        diff=(a.adaptive-a[key]).values
        tail=.025/24
        lo,hi=np.quantile(diff[draws].mean(1),[tail,1-tail])
        hits+=int(e>r and lo>0)
        stats.append([e,r,key,diff.mean(),lo,hi,sum(diff>0),sum(diff==0),sum(diff<0)])
pd.DataFrame(stats,columns='e r arm delta low high W T L'.split()).to_csv(out/'paired.csv',index=False)
print('PASS' if hits==24 and len(names)>=8 else 'HOLD',hits,'of 24 positive',len(names),'tables',len(df),'cells')
