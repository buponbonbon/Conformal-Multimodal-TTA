# RUN 453 Fit the observable A-versus-B ridge gate on 18 previous sources only.
from zoo15 import *
from safe18 import Audit,bounds
from joint12 import sys
from portfolio import contrasts
from pathlib import Path
from multiprocessing import Pool
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
import json,time
features=['e','r','b','ratio','spread','confidence','initial','afford','balance','near']
def cases(S,y,seed):
    rng=np.random.default_rng(seed)
    o=np.zeros(len(y),int);o[rng.permutation(len(y))[:179]]=1
    c=np.where(o,rng.integers(1,4,len(y)),rng.integers(2,6,len(y)))
    d=contrasts(S,[(i,i+1) for i in range(0,20,2)])
    for e,r in [(1,0),(3,1),(5,0)]:
        a=Audit(d,o,c,e,r)
        for b in [64,128,192,256]:
            yield a,b
def design(a,b,S,x):
    assert (x[a.o==0]==-1).all()
    v,live,l,h=a.scores(x,a.o)
    return [a.e,a.r,b,b/a.c[a.o==0].sum(),S.std(0).mean(),abs(S.mean(0)-.5).mean(),sum(~live),a.c[a.o==1].mean(),x[a.o>0].mean(),np.minimum(abs(l),abs(h)).mean()]
def check(a,b,y,arm):
    start=time.perf_counter()
    s=a.run(y,b,arm)
    ms=1000*(time.perf_counter()-start)
    assert np.all((s==a.o)|(s==a.o+1)) and (s-a.o)@a.c<=b
    l,h=bounds(a.d,y,s,a.e,a.r)
    val=int(((l>0)|(h<=0)).sum())
    assert val==a.val(y,s)
    return val,ms
def task(path):
    df=pd.read_csv(path,low_memory=False)
    S,y=fit(df.iloc[:,:-1],pd.factorize(df.iloc[:,-1],sort=True)[0],453)
    rows=[]
    for a,b in cases(S,y,453):
        f=design(a,b,S,np.where(a.o,y,-1))
        rows.append([path.stem,*f,*[check(a,b,y,arm)[0] for arm in ['A','B']]])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1]);rows=[]
    with Pool(2) as pool:
        for g in pool.imap(task,sorted(Path('/tmp/bench243').glob('*.csv'))):
            rows+=g;print(g[0][0])
    t=pd.DataFrame(rows,columns=['source']+features+['A','B'])
    assert len(t)==216
    t.to_csv(out/'development.csv',index=False)
    scaler=StandardScaler().fit(t[features])
    model=Ridge(alpha=10).fit(scaler.transform(t[features]),t.A-t.B)
    weights=model.coef_/scaler.scale_
    (out/'gate.json').write_text(json.dumps([model.intercept_-weights@scaler.mean_,*weights]))
    print('PASS 216 training cells. A beats B',sum(t.A>t.B),'loses',sum(t.B>t.A))
