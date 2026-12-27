# RUN 306 Freeze E307 code before first evaluation. Download UCI in precommitted order, validate schema, fit models with seed 306 split.
# RUN 307 External 5 sources, paired ablation, CI by source. Ten portable packets verified and saved temporarily.
from data import *
from engine import archive,solve,upper
from auditcheck import verify
import io,zipfile,urllib.request
import pandas as pd
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier
from sklearn.model_selection import train_test_split

sources=[
(94,'spambase','spambase.data'),
(73,'mushroom','agaricus-lepiota.data'),
(267,'banknote+authentication','data_banknote_authentication.txt'),
(468,'online+shoppers+purchasing+intention+dataset','online_shoppers_intention.csv'),
(545,'rice+cammeo+and+osmancik','rice_cammeo_osmancik.xlsx'),
(22,'chess+king+rook+vs+king+pawn','kr-vs-kp.data'),
(264,'eeg+eye+state','eeg eye state.arff'),
(372,'htru2','htru_2.csv')]
def member(raw,suffix,level=0):
    z=zipfile.ZipFile(io.BytesIO(raw))
    for f in z.namelist():
        if f.lower().endswith(suffix) and '__MACOSX' not in f:return z.read(f)
    if not level:
        for f in z.namelist():
            if f.lower().endswith('.zip'):
                try:return member(z.read(f),suffix,1)
                except KeyError:pass
    raise KeyError(suffix)
def fit(idx,raw):
    src,slug,file=sources[idx]
    body=member(raw,file)
    if src==545:df=pd.read_excel(io.BytesIO(body))
    elif src==264:
        from scipy.io import arff
        df=pd.DataFrame(arff.loadarff(io.StringIO(body.decode()))[0])
    else:df=pd.read_csv(io.BytesIO(body),header=0 if src==468 else None)
    if src==73:df=df.iloc[:,list(range(1,df.shape[1]))+[0]]
    y=pd.factorize(df.iloc[:,-1],sort=True)[0]
    assert len(y)>1024 and set(y)=={0,1}
    def split(ids,k):return train_test_split(ids,test_size=k,stratify=y[ids],random_state=306)
    train,test=split(np.arange(len(y)),1024)
    if len(train)>4096:_,train=split(train,4096)
    assert not set(train)&set(test)
    X=df.iloc[np.r_[train,test],:-1].copy()
    for col in X.select_dtypes(exclude='number'):
        X[col]=pd.Categorical(X[col],categories=X[col].iloc[:len(train)].dropna().unique()).codes
    X=X.replace([np.inf,-np.inf],np.nan).fillna(X.iloc[:len(train)].median()).fillna(0).to_numpy(dtype=float)
    r=[]
    for cls in [RandomForestClassifier,ExtraTreesClassifier]:
        for j in range(5):
            for depth in [8,4]:
                model=cls(n_estimators=32,max_depth=depth,random_state=24402+j,n_jobs=1)
                model.fit(X[:len(train)],y[train])
                r.append(model.predict_proba(X[len(train):])[:,1])
    s=np.array(r)
    np.savez(f'/tmp/uci{src}.npz',S=s,y=y[test])
    return dict(id=src,source=slug,train=len(train),n=len(y),raw=hashlib.sha256(raw).hexdigest(),
                scores=hashlib.sha256(s.tobytes()+y[test].tobytes()).hexdigest())

def prepare():
    selected=[]
    for idx,(src,slug,file) in enumerate(sources):
        url=f'https://archive.ics.uci.edu/static/public/{src}/{slug}.zip'
        try:
            raw=urllib.request.urlopen(url,timeout=30).read()
            result=fit(idx,raw)
        except (OSError,KeyError,zipfile.BadZipFile) as e:
            print(src,str(e)[:140])
            continue
        selected.append(result)
        print(src,result['train'])
        if len(selected)==5:break
    Path('results/E306/sources.json').write_text(json.dumps(selected,indent=2))
    assert len(selected)==5
    print('PASS 5 UCI sources and fitted panels hashed')
def evaluate():
    diffs=[]
    with open('results/E307/results.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source m pairs_width high_order_width pairs_exact high_order_exact'.split())
        for src in json.loads(Path('results/E306/sources.json').read_text()):
            gains=[]
            with np.load('/tmp/uci%d.npz'%src['id']) as r:s,y=r['S'],r['y']
            assert hashlib.sha256(s.tobytes()+y.tobytes()).hexdigest()==src['scores']
            for m in (10,20):
                a=archive(s,y,m)
                p=solve(a,m if m==10 else 3,8 if m==10 else 3)
                verify(a,p)
                pair=[x for x in p['cuts'] if x[0].bit_count()<=2]
                u=upper(m,1024,pair)
                verify(a,dict(p,cuts=pair,degree=2,hi=u))
                old=np.array([u[b]-p['lo'][b] for b in GRID])
                new=np.array([p['hi'][b]-p['lo'][b] for b in GRID])
                assert (old>=new).all()
                gains.append(float((old-new).mean()))
                w.writerow([src['source'],m,old.sum(),new.sum(),sum(old==0),sum(new==0)])
            diffs.append(np.mean(gains))
    assert len(diffs)==5
    ci=np.percentile(np.random.default_rng(307).choice(diffs,(10000,5)).mean(1),[2.5,97.5])
    print('PASS' if ci[0]>0 else 'HOLD','mean gain %.5f decisions bootstrap CI %.5f to %.5f'%(np.mean(diffs),*ci))
if __name__=='__main__':
    if sys.argv[1]=='306':prepare()
    else:evaluate()
