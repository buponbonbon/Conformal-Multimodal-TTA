import numpy as np,pandas as pd,hashlib
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier
from multiprocessing import Pool
def fit(file):
    df=pd.read_csv(file,low_memory=False)
    y=pd.factorize(df.iloc[:,-1],sort=True)[0]
    assert set(y)=={0,1}
    def split(idx,n):return train_test_split(idx,test_size=n,stratify=y[idx],random_state=24401)
    train,hold=split(np.arange(len(y)),2048)
    a,b=split(hold,1024)
    if len(train)>4096:_,train=split(train,4096)
    X=df.iloc[np.r_[train,a,b],:-1].copy()
    for col in X.select_dtypes(exclude='number'):
        X[col]=pd.Categorical(X[col],categories=X[col].iloc[:len(train)].dropna().unique()).codes
    X=X.replace([np.inf,-np.inf],np.nan).fillna(X.iloc[:len(train)].median()).fillna(0).to_numpy(dtype=float)
    S=[]
    for cls in [RandomForestClassifier,ExtraTreesClassifier]:
        for j in range(5):
            for depth in [8,4]:
                model=cls(n_estimators=32,max_depth=depth,random_state=24402+j,n_jobs=1)
                model.fit(X[:len(train)],y[train])
                S.append(model.predict_proba(X[len(train):])[:,1])
    S=np.array(S);z=y[np.r_[a,b]]
    np.savez('/tmp/scores244/'+file.stem,S=S,y=z)
    return file.stem,len(y),len(train),X.shape[1],sum(y[a]),sum(y[b]),hashlib.sha256(S.tobytes()+z.tobytes()).hexdigest()
if __name__=='__main__':
    Path('/tmp/scores244').mkdir(exist_ok=True)
    with Pool(3) as pool:
        for row in pool.imap(fit,sorted(Path('/tmp/bench243').glob('*.csv'))):print(*row,flush=True)
