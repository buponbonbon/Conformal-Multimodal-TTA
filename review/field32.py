# RUN 568 Frozen external human response-time comparisons, k=1,2,3.
import numpy as np,pandas as pd,pyreadr,hashlib,sys,urllib.request
from scipy.stats import rankdata
from pathlib import Path
from itertools import combinations
from free32 import formula
def load(repo,key,sha):
 p=Path('/tmp/'+key+'.rda')
 if not p.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/cran/'+repo+'/master/data/'+p.name,p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return next(iter(pyreadr.read_r(str(p)).values()))
def sources():
 d=load('afex','fhch2010','419c9102c4900db0b81c6ecedbe9339dcc3a5253c65af09eabf8123eb7489ca2')
 d=d[d.task=='lexdec'].sort_values(['item','id']).drop_duplicates(['item','id'])
 d=d[d.groupby('item',observed=True).id.transform('size')>=6].groupby('item',observed=True).head(6)
 yield 'word',((d.stimulus=='word')==d.correct).to_numpy().astype(int),d.rt.to_numpy()
 d=load('rtdists','rr98','91ff255d3cb557fc98692517163eb5b9615d4e6e05e98992b3a0d164945724d8')
 d=d.sort_values(['strength','id','session','block','trial'])
 d=d[d.groupby('strength').cumcount()<d.groupby('strength').id.transform('size')//6*6]
 yield 'brightness',(d.response=='light').to_numpy().astype(int),d.rt.to_numpy()
def test(v,t):
 assert (t>0).all()
 y=v[:,4];changed=sum(1<<i for i in range(12) if y[i]!=v[i,5])
 groups=[(i,) for i in range(4)]+list(combinations(range(4),2))
 s=np.array([a[:,g].sum(1) for g in groups for a in (v,-t)])
 R=2*rankdata(s,axis=1);D=R[::2]-R[1::2]
 M=np.array([i for i in range(4096) if i.bit_count()<=4]);bits=((M[:,None]>>np.arange(12))&1)
 Z=bits^y;p=Z.sum(1)
 f=50*(Z@D.T)>p[:,None]*(12-p[:,None])
 delta=f!=f[0]
 for k in range(1,4):
    live=~delta[bits.sum(1)<=k].any(0)
    E=M[(bits.sum(1)==k+1)&delta[:,live].any(1)].tolist()
    def close(S):
        while True:
            prev=S
            for d in E:
                if (d&S).bit_count()==k:S|=d
            if S==prev:return S
    F=close(7);B=7
    for d in E:
        if d&7==changed&7 and (d&7).bit_count()==k:B|=d
    c=np.rint(t[:,5]*1e6).astype(int)
    price=lambda s:sum(w for i,w in enumerate(c) if 1<<i&s)
    fixed,worst=formula(12,k,7,E,c)
    assert fixed==price(F) and price(B)<=worst<=fixed and B&~F==0
    yield [k,live.sum(),F!=7,fixed,worst,price(B),(F&changed).bit_count()>k,(B&changed).bit_count()>k]
if __name__=='__main__':
 rows=[]
 for name,a,t in sources():
    v=a.reshape(-1,6);t=t.reshape(-1,6)
    ids=np.random.default_rng(568).permutation(len(v))
    print(name,len(v))
    for i in range(len(ids)//12):
        j=ids[12*i:12*i+12]
        for row in test(v[j],t[j]):rows.append([name,i]+row)
 x=pd.DataFrame(rows,columns='source block k stable opportunity fixed worst realized stopF stopA'.split())
 x.to_csv('results/E'+sys.argv[1]+'/external.csv',index=False)
 ok=True
 for key,g in x.groupby(['source','k']):
    red=1-g.realized.sum()/g.fixed.sum()
    if key[1]==2:ok &= red>=.1
    print(key,len(g),sum(g.stable==0),sum(g.opportunity),g.fixed.sum(),g.worst.sum(),g.realized.sum(),sum(g.stopF),sum(g.stopA),round(red,5))
 print('PASS' if ok else 'HOLD','10% time saving on both external sources')
