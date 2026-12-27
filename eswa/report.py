import pandas as pd,numpy as np
d=pd.read_csv('results/E197/replay.csv')
assert len(d)==3360 and d.groupby(['source','n','models','method']).size().eq(10).all()
assert d.groupby(['source','n','models','version']).certified.nunique().eq(1).all()
def costs(q):return q.groupby(['source','method']).new.sum().unstack()
p=d[(d.n==2048)&(d.models==20)]
c=costs(p);b=c[['max','sum']].sum().idxmin()
c['gain']=c[b]-c.transfer
print("\n".join(l.rstrip() for l in c.to_string().splitlines()),c.sum(),sep='\n')
x=np.random.default_rng(19302).integers(0,len(c),(10000,len(c)))
print(b,'gain',1-c.transfer.sum()/c[b].sum(),'wins',sum(c.gain>0),'CI',np.quantile(c.gain.values[x].sum(1)/c[b].values[x].sum(1),[.025,.975]))
for q in (p,d):
 print(q.groupby('method')[['new','transfers','audits','ms']].sum().to_string())
 print('first',q[q.version==1].groupby('method').new.sum().to_dict())
 print('opportunities',sum(q[(q.method=='transfer')&(q.version>1)].models-1))
print(d.groupby(['n','models','method']).new.sum().unstack().to_string())
