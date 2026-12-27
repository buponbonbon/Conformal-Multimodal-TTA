from prelabel import *
from pathlib import Path
import urllib.request as u,bz2,hashlib,io,csv,json,time
from sklearn.datasets import load_svmlight_file
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import train_test_split
def split(X,y,n):return train_test_split(X,y,test_size=n,random_state=20501,stratify=y)

if __name__=="__main__":
 for key in ['pendigits','satimage','letter','shuttle','usps']:
    for suffix in (['', '.bz2'] if key in ['pendigits','usps'] else ['.scale']):
        try:
            name=key+suffix
            raw=u.urlopen('https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/multiclass/'+name,timeout=22).read()
            x,y=load_svmlight_file(io.BytesIO(bz2.decompress(raw) if suffix.endswith('.bz2') else raw))
            break
        except Exception as e:print(name,repr(e),flush=True)
    else:continue
    X,T,Y,z=split(x.toarray(),y.astype(int)%2,512)
    if len(Y)>4000:_,X,_,Y=split(X,Y,4000)
    scores=[DecisionTreeClassifier(max_depth=4,random_state=19301).fit(X,Y).predict_proba(T)[:,1]]
    for i in range(9):
        m=ExtraTreesClassifier(n_estimators=30,max_depth=3+i%9,random_state=19302+i,n_jobs=1).fit(X,Y)
        scores.append(m.predict_proba(T)[:,1])
    S=np.array(scores)
    assert np.array_equal(S,np.load('/tmp/transfer205/'+key+'.npz')['S'])
    np.savez('/tmp/held_'+key,S=S[:,:256],y=z[:256])
    print(key,'verified',flush=True)
