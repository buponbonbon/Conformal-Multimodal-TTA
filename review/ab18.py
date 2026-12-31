# RUN 455 Exploratory decomposition, fresh input hashes, verify score paths and package-level sign counts.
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
class Tail(Audit):
    def oracle_pf(self,y,s,b):
        return 100000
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
        t=Tail(a.d,a.o,a.c,a.e,a.r)
        baseline=check(t,b,z,'B')[0]
        s=a.run(z,b,'B')
        # Changing all still-hidden labels cannot alter the selected path.
        assert np.array_equal(s,a.run(np.where(s,z,1-z),b,'B'))
        rows.append([name,a.e,a.r,b,baseline,a.val(z,s)])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    manifest=pd.read_csv('results/E454/manifest.csv').query('status=="ok"').set_index('source')
    rows=[]
    with Pool(2) as pool,ThreadPoolExecutor(6) as net:
        for r in pool.imap(task,net.map(download,manifest.index)):rows+=r
    ids=['source','e','r','budget']
    x=pd.read_csv('results/E454/cells.csv').merge(pd.DataFrame(rows,columns=ids+['tail','replay']),on=ids,validate='one_to_one')
    assert len(x)==12*len(manifest) and x.B.equals(x.replay) and (x['tail']>=x['first']).all()
    x[ids+['first','tail','B']].to_csv(out/'ablation.csv',index=False)
    x['package']=x.source.str.split('/').str[0]
    for arm in ['A','B','C']:
        d=(x[arm]-x['first']).groupby(x.package).mean()
        w,l=sum(d>0),sum(d<0)
        p=min(1.,2*sum(math.comb(w+l,k) for k in range(min(w,l)+1))/2**(w+l))
        print(arm,'package',w,len(d)-w-l,l,p)
    print('Tail vs PF',sum(x['tail']>x['first']),'B vs tail',sum(x.B>x['tail']),sum(x.B<x['tail']))
    print('PASS',len(x),'replayed paths and hidden complement checks')
