# RUN 466 Frozen repeated split and price test. Reuse E460, verify all inputs.
from confirm18 import *
from tree19 import Tree
manifest=pd.read_csv('results/E460/manifest.csv').query('status=="ok"').set_index('source')
def task(item):
    name,raw=item
    m=manifest.loc[name]
    assert hashlib.sha256(raw).hexdigest()==m.hash_or_error
    df=pd.read_csv(io.BytesIO(raw),index_col=0,low_memory=False)
    df=df.drop(columns=[k for k in df if k.lower() in ['id','pid','case','name','index','row','number','obsno'] or (k.lower().endswith('id') and df[k].nunique()>.5*len(df))]).drop_duplicates()
    y=pd.factorize(df[m.target],sort=True)[0]
    df=df.drop(columns=[k for k in df if np.array_equal(pd.factorize(df[k])[0],y) or np.array_equal(pd.factorize(df[k])[0],1-y)])
    rows=[]
    for seed in (1901,1902):
        S,z=fit(df,y,seed)
        for a,b in cases(S,z,seed):
            for price,c in [('mix',a.c),('cheap',np.where(a.o,1,4)),('expensive',np.where(a.o,4,1))]:
                args=(a.d,a.o,c,a.e,a.r)
                order=[Tail,Strong,Tree]
                if seed==1902:order.reverse()
                results={k:check(k(*args),b,z,'B') for k in order}
                (f,_),(u,t),(v,w)=[results[k] for k in [Tail,Strong,Tree]]
                rows.append([name,seed,price,a.e,a.r,b,f,u,v,t,w])
    return rows
if __name__=='__main__':
    out=Path('results/E'+sys.argv[1])
    with Pool(2) as cpu,ThreadPoolExecutor(6) as net:
        rows=[]
        for g in cpu.imap(task,net.map(download,manifest.index)):
            print(g[0][0])
            rows.extend(g)
            x=pd.DataFrame(rows,columns='source seed price e r budget pf base tree base_ms tree_ms'.split())
            x.to_csv(out/'cells.csv',index=False)
    assert len(x)==2808 and (x.tree>=x.base).all() and (x.base>=x.pf).all()
    print('PASS 2808 paired checks, strict vs B+',sum(x.tree>x.base),'vs PF+',sum(x.tree>x.pf))
