# RUN 442 Locked heterogeneous transfer and paired selective disclosure benchmark.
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
        S,z=fit(df,y,442)
        d=contrasts(S,list(itertools.combinations(range(20),2)))
        rng=np.random.default_rng(442)
        random=rng.permutation(256)
        review=rng.integers(1,4,256);buy=rng.integers(2,6,256)
        parts=np.array_split(d,10)
        bs=[32,64,128,192]
        rows=[]
        for arm,idx in [('random',random),('selective',np.argsort(S.mean(0),kind='stable'))]:
            o=np.zeros(256,int);o[idx[:179]]=1
            c=np.where(o,review,buy)
            order=np.argsort(-abs(d).sum(0)/c,kind='stable')
            for e,r in [(1,0),(3,1)]:
                masks=np.hstack([solve(p,z,o,c,e,r,bs)[0] for p in parts])
                data=cuts(d,z,o,c,e,r)
                for b,mask in zip(bs,masks):
                    s=o.copy();s[order[c[order].cumsum()<=b]]+=1
                    l,h=np.hstack([scan(p,z,s,e,r) for p in parts])
                    lo=int(((l>0)|(h<=0)).sum())
                    best=count13(data,mask,b)[1]
                    assert lo<=best<=mask.sum()<=190
                    rows.append([name,arm,e,r,b,lo,int(mask.sum()),best])
        return [name,sha,'ok',target,len(y),min(np.bincount(y))/len(y)],rows
    except AssertionError:raise
    except Exception as exc:return [name,sha,type(exc).__name__],[]
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    names=Path('review/roster16.txt').read_text().split()
    manifest=[];rows=[]
    with Pool(2) as cpu, ThreadPoolExecutor(8) as net:
        for meta,z in cpu.imap(process,net.map(download,names)):
            print(meta[0],meta[2] if len(meta)>2 else 'access')
            manifest.append(meta);rows+=z
    pd.DataFrame(manifest,columns='source hash_or_error status target n minority'.split()).to_csv(out/'manifest.csv',index=False)
    x=pd.DataFrame(rows,columns='source arm e r budget feasible individual full'.split())
    x.to_csv(out/'cells.csv',index=False)
    x['strict']=x.individual>x.full
    g=x.groupby(['source','arm']).strict.mean().unstack()
    assert len(x)==16*len(g) and len(g)>0
    g.to_csv(out/'paired.csv')
    n=len(g);k=sum(g.random>.1)
    power=pd.read_csv('results/E441/power.csv').set_index('n').loc[n,'power']
    p=binomtest(k,n).pvalue
    print('PASS' if n>=49 and power>=.8 and p<.05 and k>n/2 else 'HOLD',k,'of',n,'nominal power',round(power,4),'sign p',p)
