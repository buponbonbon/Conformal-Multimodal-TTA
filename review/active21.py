# RUN 487 Matched fixed-score ActiveLab controls on 37 PMLB tasks, secondary only.
from grid21 import *
import cleanlab
from cleanlab.multiannotator import get_active_learning_scores
assert cleanlab.__version__=='2.7.1'
manifest=pd.read_csv('results/E481b/manifest.csv').set_index('source')
def task(item):
    n,raw=item
    assert hashlib.sha256(raw).hexdigest()==manifest.loc[n,'hash']
    df=pd.read_csv(io.BytesIO(gzip.decompress(raw)),sep='\t').drop_duplicates()
    target=df.pop('target')
    S,z=fit(df,(target==target.mode().iloc[0]).astype(int).values,2101)
    rows=[]
    for a,b in cases(S,z,2101):
        mask=a.o>0
        probs=np.column_stack([1-S.mean(0),S.mean(0)]).clip(1e-10,1-1e-10)
        quality=np.empty(len(z))
        quality[mask],quality[~mask]=get_active_learning_scores(z[mask,None],probs[mask],probs[~mask])
        assert np.isfinite(quality).all()
        row=[n,a.e,a.r,b,a.val(z,a.o)]
        for v in (quality,-(1-quality)/a.c):
            s=a.o.copy();cash=b
            for i in np.argsort(v,kind='stable'):
                if a.c[i]<=cash:s[i]+=1;cash-=a.c[i]
            l,h=bounds(a.d,z,s,a.e,a.r)
            assert (s-a.o)@a.c<=b and a.val(z,s)==sum((l>0)|(h<=0))
            row.append(a.val(z,s))
        rows.append(row)
    return rows
if __name__=='__main__':
    with Pool(2) as cpu,ThreadPoolExecutor(6) as net:
        rows=[]
        for g in cpu.imap(task,net.map(fetch,manifest.index)):
            rows.extend(g);print(g[0][0])
    x=pd.read_csv('results/E481b/cells.csv').merge(pd.DataFrame(rows,columns='source e r budget initial AL adjusted'.split()),validate='one_to_one')
    assert len(x)==444
    x.to_csv(Path('results/E'+sys.argv[1])/'control.csv',index=False)
    for k in ('AL','adjusted'):
        d=x.bp-x[k]
        print(k,x[k].sum(),sum(d>0),sum(d==0),sum(d<0))
    print('PASS 444 matched pairs per control')
