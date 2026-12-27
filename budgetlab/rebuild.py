from prelabel import solve,contrasts
import pandas as pd,numpy as np,io,urllib.request,hashlib,time,json,sys
from pathlib import Path
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier,GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from scipy.optimize import milp,LinearConstraint,Bounds
def panel(key):
    raw=urllib.request.urlopen(f'https://media.githubusercontent.com/media/EpistasisLab/pmlb/master/datasets/{key}/{key}.tsv.gz',timeout=25).read()
    frame=pd.read_csv(io.BytesIO(raw),compression='gzip',sep='\t')
    y=frame.pop('target')
    assert y.nunique()==2
    def split(x,y,n):return train_test_split(x,y,test_size=n,stratify=y,random_state=21301)
    x,t,y,z=split(frame.to_numpy(),y,256)
    if len(y)>3000:_,x,_,y=split(x,y,3000)
    if np.isnan(x).any() or np.isnan(t).any():
        from sklearn.impute import SimpleImputer
        imputer=SimpleImputer(strategy="median").fit(x)
        x,t=imputer.transform(x),imputer.transform(t)
    models=[DecisionTreeClassifier(max_depth=i,random_state=21301) for i in (8,3)]
    for cls in [RandomForestClassifier,ExtraTreesClassifier]:
        models.extend(cls(n_estimators=50,max_depth=i,random_state=21301) for i in (None,3))
    models.extend(GradientBoostingClassifier(n_estimators=i,random_state=21301) for i in (60,10))
    models.extend(make_pipeline(StandardScaler(),LogisticRegression(C=c,max_iter=2000)) for c in (1,.01))
    np.save('/tmp/truth_'+key,np.asarray(z==max(y),int))
    return np.array([m.fit(x,y).predict_proba(t)[:,1] for m in models]),hashlib.sha256(raw).hexdigest()
def control(d):
    n=d.shape[1];s=abs(d).sum(1)//2;q=(d>0).sum(1)
    A=abs(d); b=s-n*n//200
    for i in range(2):
        if i:
            A=np.vstack([A,50*abs(d)+abs(n-2*q)[:,None]])
            b=np.r_[b,50*s-q*(n-q)]
        r=milp(np.ones(n),integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(A,b,np.inf),options=dict(time_limit=60,mip_rel_gap=0.))
        assert r.success and r.mip_gap==0 and (A@np.rint(r.x)>=b).all(),r.message
        yield round(r.fun)
if __name__=='__main__':
    path=Path('results/E'+sys.argv[1])
    for key in sys.argv[2:]:
        try:
            S,h=panel(key)
            np.save('/tmp/nat_'+key,S)
            start=time.perf_counter()
            d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
            result,proof=solve(d)
            elapsed=time.perf_counter()-start
            controls=list(control(d))
            print(key,result,controls,flush=True)
            (path/(key+'.json')).write_text(json.dumps(dict(raw=h,result=result,proof=proof,controls=controls,seconds=elapsed,hash=hashlib.sha256(d.tobytes()).hexdigest()))+'\n')
        except Exception as e:print(key,repr(e)[:240],flush=True)
