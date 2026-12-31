# RUN 457 Exploratory safeguard against enhanced purchase-first with optimized terminal reviews.
from pathlib import Path
import runpy,sys,io,contextlib
from safe18 import Audit
import pandas as pd,numpy as np,math
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from transfer16 import download
from develop18 import cases,check
from zoo15 import fit
from portfolio import contrasts
import hashlib
class Strong(Audit):
    def oracle_pf(self,y,s,b):
        i=self.pick(y,s,b,'first')
        if i<0:return self.val(y,s)
        if s[i]:
            return max(self.val(y,self.tail(y,s.copy(),b)),self.bundle(y,s,b)[1])
        z=s.copy();z[i]=1
        out=[]
        for t in (0,1):
            a=y.copy();a[i]=t
            out.append(self.oracle_pf(a,z,b-self.c[i]))
        return max(out)
def task(item):
    name,raw=item
    m=manifest.loc[name]
    assert hashlib.sha256(raw).hexdigest()==m.hash_or_error
    df=pd.read_csv(io.BytesIO(raw),index_col=0,low_memory=False)
    df=df.drop(columns=[k for k in df if k.lower() in ['id','pid','case','name','index','row','number','obsno'] or (k.lower().endswith('id') and df[k].nunique()>.5*len(df))]).drop_duplicates()
    y=pd.factorize(df[m.target],sort=True)[0]
    df=df.drop(columns=[k for k in df if np.array_equal(pd.factorize(df[k])[0],y) or np.array_equal(pd.factorize(df[k])[0],1-y)])
    S,z=fit(df,y,454)
    rows=[]
    for a,b in cases(S,z,454):
        t=Strong(a.d,a.o,a.c,a.e,a.r)
        v,ms=check(t,b,z,'B')
        rows.append([name,a.e,a.r,b,v,ms])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    manifest=pd.read_csv('results/E454/manifest.csv').query('status=="ok"').set_index('source')
    rows=[]
    with Pool(2) as pool,ThreadPoolExecutor(6) as net:
        for r in pool.imap(task,net.map(download,manifest.index)):rows+=r
    ids=['source','e','r','budget']
    x=pd.read_csv('results/E455/ablation.csv').merge(pd.DataFrame(rows,columns=ids+['strong','ms']),on=ids,validate='one_to_one')
    assert len(x)==444 and (x.strong>=x['tail']).all()
    x.to_csv(out/'strong.csv',index=False)
    for k in ['first','tail','B']:
        diff=x.strong-x[k]
        print(k,sum(diff>0),sum(diff==0),sum(diff<0),diff.mean())
    print('PASS',sum(x.strong>x['tail']),'strict vs enhanced PF and zero losses')
