import numpy as np,pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.ensemble import RandomForestClassifier,ExtraTreesClassifier,HistGradientBoostingClassifier

def fit(df,y,seed):
    tr,te=train_test_split(np.arange(len(y)),test_size=256,stratify=y,random_state=seed)
    if len(tr)>768:tr,_=train_test_split(tr,train_size=768,stratify=y[tr],random_state=seed)
    X=df.iloc[np.r_[tr,te]].copy()
    n=len(tr)
    for col in X.select_dtypes(exclude='number'):
        X[col]=pd.Categorical(X[col],categories=X[col].iloc[:n].dropna().unique()).codes
    X=X.astype(float).replace([np.inf,-np.inf],np.nan)
    X=X.fillna(X.iloc[:n].median()).fillna(0).to_numpy()
    X=StandardScaler().fit(X[:n]).transform(X)
    ans=[]
    for j in range(2):
        k=seed+j
        models=[LogisticRegression(C=[.1,2][j],max_iter=500),KNeighborsClassifier(5+10*j),
          GaussianNB(var_smoothing=[1e-8,.01][j]),SVC(C=1+j,gamma='scale',probability=True,random_state=k),
          RandomForestClassifier(n_estimators=32,max_depth=4+4*j,random_state=k),
          ExtraTreesClassifier(n_estimators=32,max_depth=4+4*j,random_state=k),
          HistGradientBoostingClassifier(max_iter=30,max_leaf_nodes=7+8*j,random_state=k),
          MLPClassifier(hidden_layer_sizes=(16+16*j,),max_iter=200,early_stopping=True,random_state=k),
          LinearDiscriminantAnalysis(solver='lsqr',shrinkage=[.2,.8][j]),
          DecisionTreeClassifier(max_depth=3+4*j,random_state=k)]
        for model in models:
            model.fit(X[:n],y[tr])
            ans.append(model.predict_proba(X[n:])[:,1])
    S=np.array(ans)
    assert S.shape==(20,256) and np.isfinite(S).all()
    return S,y[te]
