# RUN 460 Independent task confirmation of B+ against enhanced PF with a minimum task win frequency.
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
from strong18 import Strong
from ab18 import Tail
old=''.join(Path('results/E'+k+'/'+file).read_text() for k,file in [('391b','log.txt'),('422','log.txt'),('436','log.txt'),('442','manifest.csv'),('454','manifest.csv')])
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
        S,z=fit(df,y,460)
    except AssertionError:raise
    except Exception as exc:return [name,sha,type(exc).__name__],[]
    rows=[]
    for a,b in cases(S,z,460):
        args=(a.d,a.o,a.c,a.e,a.r)
        ref,t=check(Tail(*args),b,z,'B')
        test,u=check(Strong(*args),b,z,'B')
        assert test>=ref
        rows.append([name,a.e,a.r,b,ref,test,t,u])
    return [name,sha,'ok',target],rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    names=Path('review/confirm18.txt').read_text().split()
    manifest=[];rows=[]
    with Pool(2) as cpu,ThreadPoolExecutor(6) as net:
        for meta,z in cpu.imap(process,net.map(download,names)):
            print(meta[0],meta[2] if len(meta)>2 else 'access')
            manifest.append(meta);rows+=z
    m=pd.DataFrame(manifest,columns=['source','hash_or_error','status','target'])
    m.to_csv(out/'manifest.csv',index=False)
    x=pd.DataFrame(rows,columns='source e r budget ref test ref_ms test_ms'.split())
    x.to_csv(out/'cells.csv',index=False)
    d=x.test-x.ref
    g=d.groupby(x.source).sum()
    k=int(sum(g>0));n=len(g)
    assert len(x)==12*n and n>0 and m.query('status=="ok"').hash_or_error.is_unique
    p=binomtest(k,n,.1,alternative='greater').pvalue
    pkg=d.groupby(x.source.str.split('/').str[0]).mean()
    print('CI',binomtest(k,n).proportion_ci(),'packages',sum(pkg>0),len(pkg),'mean',pkg.mean())
    print('ms',x.ref_ms.median(),x.test_ms.median(),'cases',sum(d>0),sum(d==0),'delta',d.mean(),'sum',d.sum())
    print('PASS' if p<.05 and n>=20 else 'HOLD',k,'of',n,'tasks, p',p,'vs 10% task success')
