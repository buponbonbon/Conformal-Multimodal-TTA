from policy import *
from sklearn.datasets import load_svmlight_file
from concurrent.futures import ThreadPoolExecutor
import urllib.request as u,hashlib,bz2,io,warnings
folder=Path('/tmp')/out.name
folder.mkdir(exist_ok=True)
def retry():
 for n,suffix in [('sonar','undocumented/connectionist-bench/sonar/sonar.all-data'),('ionosphere','ionosphere/ionosphere.data')]:
    try:
        raw=u.urlopen('https://archive.ics.uci.edu/ml/machine-learning-databases/'+suffix,timeout=20).read()
        t=np.loadtxt(io.BytesIO(raw),dtype=str,delimiter=',')
        yield n,t[:,:-1].astype(float),(t[:,-1]==max(t[:,-1])).astype(int),hashlib.sha256(raw).hexdigest()
    except Exception as e:yield n,None,None,str(e)
with (out/'data.csv').open('w') as f,ThreadPoolExecutor(4) as pool:
 w=csv.writer(f,lineterminator='\n');w.writerow(['name','raw','test','positives','valid','warnings','source'])
 for n,x,y,h in retry():
    if x is None:w.writerow([n,0,0,0,0,0,h]);continue
    X,T,Y,Z=train_test_split(x,y,test_size=128,random_state=16501,stratify=y)
    sc=StandardScaler().fit(X)
    with warnings.catch_warnings(record=True) as warn:
        b,a=[MLPClassifier(hidden_layer_sizes=t,random_state=16501,max_iter=120,early_stopping=True).fit(sc.transform(X),Y).predict_proba(sc.transform(T))[:,1] for t in [(32,16),(8,)]]
    ok=min(max(b),max(a))>=.5
    w.writerow([n,len(y),len(Z),sum(Z),int(ok),len(warn),h]);f.flush()
    if ok:np.savez(folder/(n+'.npz'),B=b,A=a,y=Z)
