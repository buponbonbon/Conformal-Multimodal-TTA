from policy import *
from sklearn.datasets import load_svmlight_file
from concurrent.futures import ThreadPoolExecutor
import urllib.request as u,hashlib,bz2,io,warnings
base='https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/'
folder=Path('/tmp')/out.name
folder.mkdir(exist_ok=True)
names='a9a w8a cod-rna ijcnn1.tr.bz2 phishing mushrooms splice svmguide1 diabetes sonar ionosphere liver-disorders fourclass breast-cancer australian german.numer heart madelon epsilon_normalized.bz2'.split()[:-1]
def get(n):
 try:
    raw=u.urlopen(base+n,timeout=35).read()
    x,y=load_svmlight_file(io.BytesIO(bz2.decompress(raw) if n.endswith('bz2') else raw))
    return n,x.toarray(),(y==max(y)).astype(int),hashlib.sha256(raw).hexdigest()
 except Exception as e:return n,None,None,str(e)
def local():
 for fun in (sources,fresh):
    for n,x,y in fun():yield n,x,y,'E161'
with (out/'data.csv').open('w') as f,ThreadPoolExecutor(4) as pool:
 w=csv.writer(f,lineterminator='\n');w.writerow(['name','raw','test','positives','valid','warnings','source'])
 remote=pool.map(get,[n for n in names if n not in ['australian','german.numer','heart','breast-cancer']])
 for n,x,y,h in itertools.chain(remote,local()):
    if x is None:w.writerow([n,0,0,0,0,0,h]);continue
    X,T,Y,Z=train_test_split(x,y,test_size=128,random_state=16501,stratify=y)
    sc=StandardScaler().fit(X)
    with warnings.catch_warnings(record=True) as warn:
        b,a=[MLPClassifier(hidden_layer_sizes=t,random_state=16501,max_iter=120,early_stopping=True).fit(sc.transform(X),Y).predict_proba(sc.transform(T))[:,1] for t in [(32,16),(8,)]]
    ok=min(max(b),max(a))>=.5
    w.writerow([n,len(y),len(Z),sum(Z),int(ok),len(warn),h]);f.flush()
    if ok:np.savez(folder/(n+'.npz'),B=b,A=a,y=Z)
