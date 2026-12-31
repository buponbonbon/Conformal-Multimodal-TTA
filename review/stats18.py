# RUN 458 Recompute sign tests, effect magnitudes, package bootstrap and elapsed times. Verify rollout citation.
import csv,math,pandas as pd,numpy as np,sys,json,urllib.request
from pathlib import Path
out=Path('results/E'+sys.argv[1])
a=pd.read_csv('results/E454/cells.csv')
r=pd.read_csv('results/E454/tests.csv')
b=pd.read_csv('results/E457/strong.csv')
a=a.merge(b,on=['source','e','r','budget','first','B'],validate='one_to_one')
assert len(a)==444 and (a.B>=a['first']).all() and (a.strong>=a['tail']).all()
for z in r.itertuples():
    d=(a[z.arm]-a['first']).groupby(a.source).sum()
    n=sum(d!=0)
    p=min(1,2*sum(math.comb(n,i) for i in range(min(sum(d<0),sum(d>0))+1))/2**n)
    assert abs(p-z.p)<1e-12 and abs(d.mean()/12-z.delta)<1e-12
    print(z.arm,'adjusted',min(1,3*p))
rng=np.random.default_rng(458)
packages=a.source.str.split('/').str[0]
for arm,ref in [('B','first'),('C','first'),('B','adaptive'),('strong','tail')]:
    d=(a[arm]-a[ref]).groupby(packages).mean()
    ci=np.quantile(rng.choice(d.values,(20000,len(d))).mean(1),[.025,.975])
    print(arm,ref,'equal package',len(d),d.mean(),ci)
for arm in ['first_ms','B_ms','ms']:
    print(arm,a[arm].median(),a[arm].quantile(.95))
for key,z in a.groupby(['e','r']):
    print('regime',*key,sum(z.B>z['first']),sum(z.B-z['first']))
print('joint mean',a[['first','adaptive','A','B','C','AL','ALcost','tail','strong']].mean().to_dict())
try:
    j=json.load(urllib.request.urlopen('https://api.crossref.org/works/10.1023/A:1009635226865',timeout=10))['message']
    (out/'source.json').write_text(json.dumps({k:j.get(k) for k in ['title','author','page','issued','volume','container-title','abstract']},indent=2))
except Exception as e:print(str(e))
print('PASS all locked tests matched')
