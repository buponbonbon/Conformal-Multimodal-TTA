# RUN 454 One frozen test on new tasks of hybrid A, safe switch B, trained gate C, PF, adaptive and ActiveLab.
from zoo15 import *
from joint12 import solve,cuts,scan,sys,itertools
from count13 import count13
from portfolio import contrasts
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
import io,urllib.request,hashlib
from scipy.stats import binomtest
def download(name):
    try:
        return name,urllib.request.urlopen('https://vincentarelbundock.github.io/Rdatasets/csv/'+name+'.csv',timeout=18).read()
    except Exception as exc:return name,str(exc)
from develop18 import cases,check,design
import json,time
import cleanlab
from cleanlab.multiannotator import get_active_learning_scores
assert cleanlab.__version__=='2.7.1'
gate=np.array(json.loads(Path('results/E453/gate.json').read_text()))
old=''.join(Path('results/E'+k+'/'+file).read_text() for k,file in [('391b','log.txt'),('422','log.txt'),('436','log.txt'),('442','manifest.csv')])
def process(item):
    name,raw=item
    if isinstance(raw,str):return [name,raw],[]
    sha=hashlib.sha256(raw).hexdigest()
    try:
        df=pd.read_csv(io.BytesIO(raw),index_col=0,low_memory=False)
        df=df.drop(columns=[k for k in df if k.lower() in ['id','pid','case','name','index','row','number','obsno'] or (k.lower().endswith('id') and df[k].nunique()>.5*len(df))]).drop_duplicates()
        for target in df:
            codes=pd.factorize(df[target],sort=True)[0]
            if codes.min()==0 and codes.max()==1 and min(np.bincount(codes))>=25:break
        else:return [name,sha,'class'],[]
        y=codes
        df=df.drop(columns=[k for k in df if np.array_equal(pd.factorize(df[k])[0],y) or np.array_equal(pd.factorize(df[k])[0],1-y)])
        if len(df)<400 or df.shape[1]<2:return [name,sha,'size'],[]
        if sha in old:return [name,sha,'previous'],[]
        S,z=fit(df,y,454)
    except AssertionError:raise
    except Exception as exc:return [name,sha,type(exc).__name__],[]
    rows=[]
    for a,b in cases(S,z,454):
        mask=a.o>0
        x=np.where(mask,z,-1)
        feat=design(a,b,S,x)
        choose='A' if gate@np.r_[1.,feat]>0 else 'B'
        scores={}
        for arm in ['first','adaptive','A','B']:
            scores[arm]=check(a,b,z,arm)
        assert scores['B'][0]>=scores['first'][0]
        scores['C']=scores[choose]
        probs=np.column_stack([1-S.mean(0),S.mean(0)]).clip(1e-10,1-1e-10)
        quality=np.empty(len(z))
        quality[mask],quality[~mask]=get_active_learning_scores(x[mask,None],probs[mask],probs[~mask])
        assert np.isfinite(quality).all()
        for arm,v in [('AL',quality),('ALcost',-(1-quality)/a.c)]:
            s=a.o.copy();cash=b
            for i in np.argsort(v,kind='stable'):
                if a.c[i]<=cash:s[i]+=1;cash-=a.c[i]
            assert (s-a.o)@a.c<=b
            scores[arm]=a.val(z,s),None
        rows.append([name,a.e,a.r,b,choose,*[scores[k][0] for k in arms],*[scores[k][1] for k in arms[:4]]])
    return [name,sha,'ok',target],rows
arms=['first','adaptive','A','B','C','AL','ALcost']
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    names=Path('review/roster18.txt').read_text().split()
    manifest=[];rows=[]
    with Pool(2) as cpu,ThreadPoolExecutor(6) as net:
        for meta,z in cpu.imap(process,net.map(download,names)):
            print(meta[0],meta[2] if len(meta)>2 else 'access')
            manifest.append(meta);rows+=z
    m=pd.DataFrame(manifest,columns=['source','hash_or_error','status','target'])
    m.to_csv(out/'manifest.csv',index=False)
    x=pd.DataFrame(rows,columns=['source','e','r','budget','choice',*arms,*[k+'_ms' for k in arms[:4]]])
    x.to_csv(out/'cells.csv',index=False)
    g=x.groupby('source')[arms].sum()
    assert len(x)==12*len(g) and len(g)>0 and m.query('status=="ok"').hash_or_error.is_unique
    stats=[]
    for key in arms[1:]:
        d=g[key]-g['first']
        w,l=sum(d>0),sum(d<0)
        p=binomtest(w,w+l).pvalue if w+l else 1
        v=x[key]-x['first']
        stats.append([key,w,len(d)-w-l,l,d.mean()/12,p,sum(v>0),sum(v==0),sum(v<0),v.min(),v.max()])
    t=pd.DataFrame(stats,columns='arm W T L delta p wins ties losses worst best'.split())
    t.to_csv(out/'tests.csv',index=False)
    passed=t[t.arm.isin(['A','B','C'])&(t.delta>0)&(t.p<.05/3)].arm.tolist()
    print('PASS' if passed and len(g)>=20 else 'HOLD',len(g),'new tasks',len(x),'cells. Superior vs PF',passed if len(g)>=20 else [])
