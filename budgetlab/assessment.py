import numpy as np,pandas as pd,itertools
from portfolio import verdict,contrasts
from checkproof import check
from pathlib import Path
import json
f=pd.read_csv('results/E245/run.csv')
assert len(f)==360 and not f.duplicated(['source','split','m','method']).any()
f['width']=f.hi-f.lo; f['tight']=f.width==0
for m,t in f.groupby('m'):
 print(m,t.groupby('method').agg({'width':['sum','mean'],'tight':'sum','elapsed':['mean','max'],'lo':'mean','hi':'mean'}))
 z=t.pivot(index=['source','split'],columns='method',values='width')
 u=z.pop('recovery')
 for col,v in [('strongest',z[z.mean().idxmin()]),('virtual',z.min(1))]:
    g=(v-u).groupby('source').mean()
    ci=np.percentile(np.random.default_rng(24401).choice(g.to_numpy(),(10000,len(g))).mean(1),[2.5,97.5])
    print(m,col,z.mean().idxmin(),v.sum(),g.mean(),ci,(g>0).sum(),(g<0).sum())
 print('solver status',t.groupby(['method','status']).size().to_dict())
 print('nontrivial',sum((t.method=='recovery')&(t.seed<m)))
for row in f[f.method=='recovery'].itertuples():
 k=row.source
 data=np.load('/tmp/scores244/'+k+'.npz');ix=slice(1024*row.split,1024*(row.split+1))
 obj=json.loads(Path(f'results/E245/{k}_{row.split}_{row.m}.json').read_text())
 assert (obj['lo'],obj['hi'])==(row.lo,row.hi)
 check(data['S'][:,ix],data['y'][ix],row.m,'recovery',obj)
print('72 packets independently replayed')
for v in range(4,7):
 edges=list(itertools.combinations(range(v),2))
 y=np.array([0]*v+[1])
 S=np.zeros((len(edges)+1,v+1))
 for i,e in enumerate(edges):S[i,list(e)]=1
 d=contrasts(S,[(i,len(edges)) for i in range(len(edges))])
 assert np.array_equal(d,S[:-1]*(v+1)-2)
 for x in itertools.product((0,1),repeat=v+1):
    a=verdict(d,np.where(x,y,-1))
    assert list(a)==[-x[i]*x[j] for i,j in edges]
 print('vertices masks graphs',v,2**(v+1),2**len(edges))
