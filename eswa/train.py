import numpy as np,urllib.request as u,io,hashlib,bz2,csv
from pathlib import Path
from sklearn.datasets import load_svmlight_file
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
folder=Path('/tmp/trajectories194')
folder.mkdir(exist_ok=True)
def split(x,y,n):
 return train_test_split(x,y,test_size=n,stratify=y,random_state=19301)
with open('results/E194/train.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('source rows train p256 p512 p1024 p2048 changes hash'.split())
 for r in csv.DictReader(open('results/E165/data.csv')):
    if int(r['raw'])<3000:continue
    name=r['name']
    try:
        raw=u.urlopen('https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/'+name,timeout=35).read()
        assert hashlib.sha256(raw).hexdigest()==r['source']
        x,y=load_svmlight_file(io.BytesIO(bz2.decompress(raw) if name.endswith('bz2') else raw))
        X,T,Y,z=split(x.toarray(),(y==max(y)).astype(int),2048)
        if len(Y)>4000:_,X,_,Y=split(X,Y,4000)
        scores=[np.tile(DecisionTreeClassifier(max_depth=4,random_state=19301).fit(X,Y).predict_proba(T)[:,1],(10,1))]
        for i in range(19):
            m=ExtraTreesClassifier(n_estimators=30,max_depth=3+i%9,random_state=19302+i,n_jobs=1).fit(X,Y)
            p=np.array([t.predict_proba(T)[:,1] for t in m.estimators_])
            scores.append(p.cumsum(0)[2::3]/np.arange(3,31,3)[:,None])
        S=np.array(scores).transpose(1,0,2)
        assert all(0<sum(z[:n])<n for n in (256,512,1024,2048))
        np.savez(folder/(name+'.npz'),S=S,z=z)
        w.writerow([name,len(y),len(Y),*[sum(z[:n]) for n in (256,512,1024,2048)],np.any(np.diff(S,axis=0)!=0,axis=2).sum(),r['source']]);f.flush()
    except Exception as e:print(name,repr(e),flush=True)
