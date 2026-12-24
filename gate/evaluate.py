from core import *
import io,subprocess,urllib.request,hashlib,tempfile,sklearn
from sklearn.datasets import load_digits,load_iris,load_wine
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from playwright.sync_api import sync_playwright,expect

def tables():
    for name,fn in [('digits',load_digits),('wine',load_wine),('iris',load_iris)]:
        X,Y=fn(return_X_y=True)
        for j in np.unique(Y):yield name,int(j),X,(Y==j).astype(int)
    for name,path,positive in [('ionosphere','ionosphere/ionosphere.data','g'),('sonar','undocumented/connectionist-bench/sonar/sonar.all-data','M')]:
        try:
            raw=urllib.request.urlopen('https://archive.ics.uci.edu/ml/machine-learning-databases/'+path,timeout=20).read()
            rows=list(csv.reader(io.StringIO(raw.decode())))
            rows=[r for r in rows if r]
            X=np.array([r[:-1] for r in rows],float)
            Y=np.array([r[-1].strip()==positive for r in rows],int)
            assert len(X)==(351 if name=='ionosphere' else 208) and len(set(Y))==2
            sources[name]=hashlib.sha256(raw).hexdigest()
        except Exception as e:
            sources[name]=str(e);continue
        yield name,positive,X,Y
def verify(data,r):
    y=np.array(data['y'])
    s=np.array([data[k] for k in 'BAC'])
    a=(2*rankdata(s,axis=1)).astype(int)
    D=a[0]-a[1:]
    mask=np.zeros(len(y),bool)
    if r['status']=='feasible':
        mask[np.array(r['cases'])-1]=True
        assert mask.sum()==r['adaptive']<=r['limit']
        assert r['r']==mask.sum()*r['bp']//10000
        for d,w in zip(D,r['witness']):
            assert passes(d,y,mask,r['r'])
            c=50*d
            t=w['price']
            p=np.arange(len(y)+1)
            g=np.maximum(0,(2*y-1)*(c-t))*mask
            M=min(t*p-p*(len(y)-p))+np.minimum(c-t,0).sum()+np.sort(g)[:len(y)-r['r']].sum()
            assert M==w['margin'] and M>=0
    elif r['status']=='excluded':
        assert not all(passes(d,y,~mask,0) for d in D)
    else:assert r['status']=='unresolved'

sources={}
rows=[]
example=None
js="""const a=require('./gate/planner.js'),x=JSON.parse(require('fs').readFileSync(0,'utf8'));
console.log(JSON.stringify([.75,1].flatMap(b=>[0,50,100,200,500].map(r=>a(x,r,Math.floor(x.y.length*b))))))"""
for name,j,X,Y in tables():
    X,T,y,z=train_test_split(X,Y,test_size=.4,random_state=6901,stratify=Y)
    models=[HistGradientBoostingClassifier(random_state=6901),make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000)),
            DecisionTreeClassifier(max_depth=3,random_state=6901)]
    data=dict(zip('BAC',[m.fit(X,y).predict_proba(T)[:,1].tolist() for m in models]),y=z.tolist())
    for r in json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(data).encode())):
        verify(data,r)
        if r['adaptive'] and example is None:example=data
        rows.append(dict(dataset=name,task=j,**{k:v for k,v in r.items() if k not in ('cases','witness')}))
    print(name,j,flush=True)
html=Path('gate/page.html').read_text().replace('/*PLANNER*/',Path('gate/planner.js').read_text())
Path('gate/ReviewLab.html').write_text(html)
with sync_playwright() as pw,tempfile.TemporaryDirectory() as tmp:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [390,1280]:
        p=b.new_page(viewport=dict(width=width,height=900),offline=True)
        p.set_content(html)
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        data=example or p.evaluate('data')
        p.evaluate("x=>load(x,'test')",data)
        p.fill('#bp','0')
        p.click('#go')
        with p.expect_download() as dl:p.click('#save')
        dest=Path(tmp)/'plan.json'
        dl.value.save_as(dest)
        r=json.loads(dest.read_text())
        verify(data,r)
        p.set_input_files('#replay',dest)
        expect(p.locator("#check")).to_have_text("Khớp kết quả tính lại.")
        r['adaptive']=-1
        fake=Path(tmp)/'fake.json'
        fake.write_text(json.dumps(r))
        p.set_input_files('#replay',fake)
        expect(p.locator("#check")).to_have_text("Không khớp.")
        p.fill('#cap','0')
        assert p.is_disabled('#save')
        p.close()
    b.close()
def counts(R):
    return dict(cells=len(R),excluded=sum(x['status']=='excluded' for x in R),**{k:sum(bool(x[k]) for x in R) for k in ['full','absolute','equal','adaptive']},extra=sum(bool(x['adaptive']) and not (x['absolute'] or x['equal'] or x['full']) for x in R))
save(71,dict(versions=[sklearn.__version__,np.__version__],sources=sources,ui=[390,1280],**{str(b):{name:counts([x for x in rows if (x['n']==x['limit'])==b and name in ['all',x['dataset']]]) for name in sorted({'all'}|{x['dataset'] for x in rows})} for b in [False,True]}))
with open('results/E071/tasks.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])+['r'] if 'r' not in rows[0] else list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
