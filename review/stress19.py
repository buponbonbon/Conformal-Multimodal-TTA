# RUN 470 B+ stress versus efficient PF on E454 tables with new split and pair identities.
from confirm18 import *
from safe18 import Audit,bounds
class PF(Audit):
    def run(self,y,b,arm):
        return super().run(y,b,'PF')
    def pick(self,y,s,b,arm):
        return super().pick(y,s,b,'first')
def perform(k,args,b,y):
    a=k(*args)
    start=time.perf_counter()
    s=a.run(y,b,'B')
    ms=(time.perf_counter()-start)*1000
    if k==PF:
        # PF executes purchases without building discarded switching bundles.
        # Reconstruct start of review tail and choose better bundle as in Tail.
        start=time.perf_counter()
        u=np.where(a.o==0,s,a.o)
        cash=b-(u-a.o)@a.c
        if cash>0:
            x=np.where(u,y,-1)
            z,v=a.bundle(x,u,cash)
            if v>a.val(x,s):s=z
        ms+=(time.perf_counter()-start)*1000
        assert np.array_equal(s,Tail(*args).run(y,b,'B'))
    assert ((s==a.o)|(s==a.o+1)).all() and (s-a.o)@a.c<=b
    l,h=bounds(a.d,y,s,a.e,a.r)
    mask=(l>0)|(h<=0)
    assert mask.sum()==a.val(y,s)
    return mask,ms
manifest=pd.read_csv('results/E454/manifest.csv').query('status=="ok"').set_index('source')
def task(item):
    name,raw=item
    m=manifest.loc[name]
    assert hashlib.sha256(raw).hexdigest()==m.hash_or_error
    df=pd.read_csv(io.BytesIO(raw),index_col=0,low_memory=False)
    df=df.drop(columns=[k for k in df if k.lower() in ['id','pid','case','name','index','row','number','obsno'] or (k.lower().endswith('id') and df[k].nunique()>.5*len(df))]).drop_duplicates()
    y=pd.factorize(df[m.target],sort=True)[0]
    df=df.drop(columns=[k for k in df if np.array_equal(pd.factorize(df[k])[0],y) or np.array_equal(pd.factorize(df[k])[0],1-y)])
    rows=[]
    for seed in (1903,):
        S,z=fit(df,y,seed)
        for a,b in cases(S,z,seed):
            for price,c in [('mix',a.c),('cheap',np.where(a.o,1,4)),('expensive',np.where(a.o,4,1))]:
                args=(a.d,a.o,c,a.e,a.r)
                order=[PF,Strong] if len(rows)%2 else [Strong,PF]
                results={k:perform(k,args,b,z) for k in order}
                (f,t),(u,w)=[results[k] for k in [PF,Strong]]
                rows.append([name,seed,price,a.e,a.r,b,f.sum(),u.sum(),t,w,(f&~u).sum(),(~f&u).sum()])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    with Pool(2) as cpu,ThreadPoolExecutor(6) as net:
        rows=[]
        for g in cpu.imap(task,net.map(download,manifest.index)):
            print(g[0][0])
            rows.extend(g)
            x=pd.DataFrame(rows,columns='source seed price e r budget pf base pf_ms base_ms lost gained'.split())
            x.to_csv(out/'cells.csv',index=False)
    assert len(x)==1332 and (x.base>=x.pf).all()
    d=x.base-x.pf
    g=d.groupby(x.source.str.split('/').str[0]).mean()
    nt=int((d.groupby(x.source).sum()>0).sum())
    ratio=(x.base_ms/x.pf_ms).median()
    for k,z in x.groupby('price'):
        print(k,len(z),sum(d[z.index]>0),d[z.index].sum(),(z.base_ms/z.pf_ms).median())
    print('identity',sum(x.lost>0),sum((x.lost>0)&(d==0)),x.lost.sum(),x.gained.sum())
    print('PASS counts',sum(d>0),'wins',d.sum(),'extra',nt,'tasks',g.mean(),'balanced',ratio,'ratio',nt>=10 and g.mean()>=.02 and ratio<=2 and sum(d.groupby(x.price).sum()>0)>=2)
