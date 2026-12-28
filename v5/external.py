# RUN 331 Locked external paired comparison on first ten readable distinct tables. See protocol. Store aggregate results only.
from common import *
import io,urllib.request,pandas as pd,time,resource,os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier
from scipy.optimize import milp,Bounds,LinearConstraint
sources="""MASS/birthwt low bwt
MASS/Pima.tr type -
MASS/biopsy class ID
MASS/cats Sex -
MASS/crabs sex index
MASS/survey Sex -
ISLR/Default default -
ISLR/Smarket Direction Today
ISLR/Caravan Purchase -
AER/Affairs gender -
AER/SwissLabor participation -
boot/nodal r -
boot/urine r -
MASS/quine Sex -
datasets/Titanic Survived Freq
carData/Mroz lfp -
MASS/Cars93 Origin Make,Model,Manufacturer""".splitlines()
def load(spec):
    name,target,drop=spec.split()
    url='https://vincentarelbundock.github.io/Rdatasets/csv/'+name+'.csv'
    raw=urllib.request.urlopen(url,timeout=15).read()
    df=pd.read_csv(io.BytesIO(raw),index_col=0).dropna(subset=[target])
    y=pd.factorize(df.pop(target),sort=True)[0]
    if drop!='-':df=df.drop(columns=drop.split(','))
    assert len(df)>=112 and set(y)=={0,1}
    tr,te=train_test_split(np.arange(len(y)),test_size=64,stratify=y,random_state=331)
    for col in df.select_dtypes(exclude='number'):
        df[col]=pd.Categorical(df[col],categories=df[col].iloc[tr].dropna().unique()).codes
    X=df.fillna(df.iloc[tr].median()).fillna(0).to_numpy(float)
    scores=[]
    for seed in range(4):
        for cls in [RandomForestClassifier,ExtraTreesClassifier]:
            model=cls(n_estimators=24,max_depth=5,random_state=331+seed,n_jobs=1)
            scores.append(model.fit(X[tr],y[tr]).predict_proba(X[te])[:,1])
    d=contrasts(np.array(scores),[(2*i,2*i+1) for i in range(4)])
    return d,y[te],hashlib.sha256(raw).hexdigest()
def trial(d,y,b,arm):
    A,R,_=sandwich(d,y,b)
    if arm=='mip':
        res=milp(-np.ones(64),integrality=np.ones(64),bounds=Bounds(0,1),constraints=LinearConstraint(A,-np.inf,R),options={'time_limit':.25,'mip_rel_gap':0.})
        return res.status==0 and -res.fun<64-b-.5 if res.status==0 else None
    proof=prove(d,y,b,0 if arm=='lp' else 2)
    if proof:replay(d,y,b,proof)
    return bool(proof)
def run():
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
    out=Path('results/E'+sys.argv[1])
    arms=['lp','secant','mip']
    gains=[]
    with (out/'paired.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['source','sha256','budget','arm','seconds','timeout','excluded'])
        for spec in sources:
            name=spec.split()[0]
            try:d,y,sha=load(spec)
            except Exception as e:
                print(name,type(e).__name__,str(e).strip()[:70].strip())
                continue
            counts=dict.fromkeys(arms,0)
            for b in range(0,64,2):
                shift=(b//2+len(gains))%3
                for arm in arms[shift:]+arms[:shift]:
                    start=time.perf_counter()
                    answer=trial(d,y,b,arm)
                    elapsed=time.perf_counter()-start

                    ok=int(bool(answer) and elapsed<=.25)
                    w.writerow([name,sha,b,arm,elapsed,int(elapsed>.25 or answer is None),ok])
                    counts[arm]+=ok
            print(name,counts)
            gains.append([counts['secant']-counts[a] for a in ['lp','mip']])
            if len(gains)==10:break
    assert len(gains)==10
    ci=np.percentile(np.array(gains)[np.random.default_rng(331).integers(10,size=(10000,10))].mean(1),[2.5,97.5],axis=0)
    print('CI',ci.tolist())
    print('PASS coverage 10 sources, advantage', 'PASS' if min(ci[0])>0 else 'HOLD')
if __name__=='__main__':run()
