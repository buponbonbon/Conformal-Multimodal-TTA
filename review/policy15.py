# RUN 440 Evaluate ten model classes and five cost-adjusted controls with locked source-level inference.
from zoo15 import *
from joint12 import scan,sys
from portfolio import contrasts
from blind import rank
from pathlib import Path
from scipy.stats import binomtest
from scipy.spatial.distance import cdist
def H(p):
    p=p.clip(1e-12,1-1e-12)
    return -p*np.log2(p)-(1-p)*np.log2(1-p)
def run(d,y,o,c,e,r,arm,w):
    s=o.copy();available=np.ones(len(s),bool);order=[]
    while available.any():
        visible=np.where(s,y,-1)
        l,h=scan(d,visible.clip(0),s,e,r)
        live=(l<=0)&(h>0)
        v=rank(arm if arm in ('adaptive','first') else 'first',d,visible,s,c,e,r,None,live)
        if w is not None:
            acq=w if w.ndim==1 else w[:,s>0].min(1)
            v=np.where(s,v,acq/c+v.max()+1)
        ids=np.argsort(-v,kind='stable')
        ids=ids[available[ids]][:4]
        s[ids]+=1;available[ids]=False;order.extend(ids)
        if sum(c[order])>384:break
    order=np.asarray(order)
    assert len(set(order))==len(order)
    for b in [32,64,128,192,256,384]:
        ids=order[c[order].cumsum()<=b]
        s=o.copy();s[ids]+=1
        l,h=scan(d,y,s,e,r)
        assert c[ids].sum()<=b
        yield b,((l>0)|(h<=0)).sum()
out=Path('results/E'+sys.argv[1]);rows=[]
for path in sorted(Path('/tmp/bench243').glob('*.csv')):
    df=pd.read_csv(path,low_memory=False)
    Y=pd.factorize(df.iloc[:,-1],sort=True)[0]
    for seed in [440,441]:
        S,y=fit(df.iloc[:,:-1],Y,seed)
        d=contrasts(S,[(i,i+1) for i in range(0,20,2)])
        rng=np.random.default_rng(seed+100)
        o=np.zeros(256,int);o[rng.permutation(256)[:179]]=1
        c=np.where(o,rng.integers(1,4,256),rng.integers(2,6,256))
        ent=H(S.mean(0))
        controls=dict(adaptive=None,first=None,vote=H((S>.5).mean(0)),entropy=ent,js=ent-H(S).mean(0),variance=S.var(0),distance=cdist(S.T,S.T))
        for e,r in [(1,0),(3,1)]:
            for arm,w in controls.items():
                for b,v in run(d,y,o,c,e,r,arm,w):rows.append([path.stem,seed,e,r,arm,b,v])
    print(path.stem)
a=pd.DataFrame(rows,columns='source seed e r arm budget value'.split())
assert len(a)==18*2*2*7*6
a.to_csv(out/'cells.csv',index=False)
stats=[]
for (e,r),g in a.groupby(['e','r']):
    x=g.groupby(['source','arm']).value.sum().unstack()/2
    for key in controls:
        if key=='adaptive':continue
        delta=x.adaptive-x[key]
        w,l=sum(delta>0),sum(delta<0)
        p=binomtest(w,w+l).pvalue if w+l else 1
        stats.append([e,r,key,delta.mean(),w,18-w-l,l,p])
t=pd.DataFrame(stats,columns='e r arm mean win tie loss p'.split())
t.to_csv(out/'stats.csv',index=False)
n=sum((t.win>t.loss)&(t.p<.05/12))
print('PASS 720 fits and 3024 cells. Superiority', 'PASS' if n==12 else 'HOLD',n,'of 12')
