# RUN 372 Three independent retrospective domain fixtures, 256 test, first 160 known. Require all sources, no discrepancy and report negative outcomes.
from portfolio7 import *
from rescan import bounds
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier
from sklearn.model_selection import train_test_split
import urllib.request,zipfile,io,pandas as pd
def uci(slug,suffix):
    data=urllib.request.urlopen('https://archive.ics.uci.edu/static/public/'+slug+'.zip',timeout=18).read()
    print(slug,hashlib.sha256(data).hexdigest())
    z=zipfile.ZipFile(io.BytesIO(data))
    return pd.read_csv(io.BytesIO(z.read(next(i for i in z.namelist() if i.lower().endswith(suffix)))),sep=r'\s+',header=None)
def source(name):
    if name=='Wisconsin':return load_breast_cancer(return_X_y=True)
    if name=='German':
        df=uci('144/statlog+german+credit+data','german.data-numeric')
        return df.iloc[:,:-1].values,df.iloc[:,-1].values-1
    df=uci('198/steel+plates+faults','faults.nna')
    assert df.shape[1]==34 and (df.iloc[:,-7:].sum(1)==1).all()
    return df.iloc[:,:27].values,df.iloc[:,-1].values
def fit(x,y):
    tr,te=train_test_split(np.arange(len(y)),test_size=256,random_state=372,stratify=y)
    s=[]
    for j in range(10):
        for cls in [RandomForestClassifier,ExtraTreesClassifier]:
            m=cls(n_estimators=32,max_depth=4+j%5,random_state=3720+j,n_jobs=1)
            s.append(m.fit(x[tr],y[tr]).predict_proba(x[te])[:,1])
    return contrasts(np.array(s),[(2*j,2*j+1) for j in range(10)]),y[te].astype(int)
if __name__=='__main__':
    scan=compile_oracle()
    out=Path('results/E'+sys.argv[1])
    count=0
    with open(out/'cases.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source e budget buy review joint matched_pure ceiling spent purchases checks'.split())
        for name in ['Wisconsin','German','Steel']:
            try:x,y=source(name)
            except Exception as err:
                print(name,type(err).__name__,str(err)[:80].strip() or 'unreadable');continue
            d,y=fit(x,y)
            print(name,len(x),hashlib.sha256(d.tobytes()+y.tobytes()).hexdigest())
            O=(np.arange(256)<160).astype(int)
            gen=np.random.default_rng(372)
            c=np.where(O,gen.integers(1,4,256),gen.integers(2,6,256))
            for e in [1,3,5]:
                for b,a,r,j,p,h in run(scan,d,y,O,c,e,[0,16,32,64,128,256,512],True):
                    state=O.copy();state[list(j[2])]+=1
                    lo,hi=bounds(d,y,state,e)
                    assert j[0]==int(((lo>0)|(hi<=0)).sum())
                    checks=int((state==2).sum())
                    w.writerow([name,e,b,a[0],r[0],j[0],p[0],h,-j[1],len(j[2])-checks,checks])
                    count+=1
    print('PASS' if count==63 else 'HOLD','independently checked cases',count)
