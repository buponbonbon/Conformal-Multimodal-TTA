from prelabel import *
from pathlib import Path
import urllib.request as u,bz2,hashlib,io,csv,json,time
from sklearn.datasets import load_svmlight_file
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import train_test_split
def split(X,y,n):return train_test_split(X,y,test_size=n,random_state=20501,stratify=y)
out=Path('results/E208');folder=Path('/tmp/transfer205');folder.mkdir(exist_ok=True)
with (out/'screen.csv').open('w') as f,(out/'proof.jsonl').open('w') as file:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('source pairs n single shared proposed seconds raw sha256'.split())
 for key in ['satimage','letter','shuttle']:
    for suffix in ['.scale','.scale.bz2']:
        try:
            name=key+suffix
            raw=u.urlopen('https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/multiclass/'+name,timeout=22).read()
            x,y=load_svmlight_file(io.BytesIO(bz2.decompress(raw) if suffix.endswith('.bz2') else raw))
            break
        except Exception as e:print(name,repr(e),flush=True)
    else:continue
    X,T,Y,_=split(x.toarray(),y.astype(int)%2,512)
    if len(Y)>4000:_,X,_,Y=split(X,Y,4000)
    scores=[DecisionTreeClassifier(max_depth=4,random_state=19301).fit(X,Y).predict_proba(T)[:,1]]
    for i in range(9):
        m=ExtraTreesClassifier(n_estimators=30,max_depth=3+i%9,random_state=19302+i,n_jobs=1).fit(X,Y)
        scores.append(m.predict_proba(T)[:,1])
    S=np.array(scores)
    np.savez(folder/(key+'.npz'),S=S)
    for mode in ['star','matching']:
        pairs=[(i+1,0) for i in range(5)] if mode=='star' else [(2*i,2*i+1) for i in range(5)]
        start=time.perf_counter()
        d=contrasts(S,pairs)
        result,proof=solve(d)
        file.write(json.dumps(dict(name=key,n=512,pairs=pairs,hash=hashlib.sha256(d.tobytes()).hexdigest(),proof=proof,result=result))+'\n');file.flush()
        w.writerow([key,mode,512,*result,round(time.perf_counter()-start,4),len(y),hashlib.sha256(raw).hexdigest()]);f.flush()
