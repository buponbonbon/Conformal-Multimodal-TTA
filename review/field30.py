# RUN 543 Evaluate policy loss on fixed panels, prices, package sensitivity and correction tradeoffs.
import sys,itertools
from pathlib import Path
import pandas as pd,numpy as np
sys.path[:0]=['v3']
from data import panels
from portfolio import contrasts
out=Path('results/E'+sys.argv[1])
def load(k,file='cells'):return pd.read_csv('results/E'+k+'/'+file+'.csv')
a=load('460');a['gain']=a.test-a.ref
assert (a.gain>=0).all() and a.gain.sum()==32
g=a.groupby(a.source.str.split('/').str[0]).gain.mean().to_numpy()
print('package',len(g),g.mean(),np.percentile(np.random.default_rng(543).choice(g,(20000,len(g))).mean(1),[2.5,97.5]))
print('below full',sum(a.ref<10),'wins',sum(a.gain>0))
b=load('470')
print((b.base-b.pf).groupby(b.price).agg(['sum','size']))
q=load('512c','guard')
for k in ['b','g']:
 print(k,(q[k]-q.p).sum(),sum(q[k]<q.p))
assert (q.b-q.g).sum()==33 and sum(q.b<q.p)==1 and sum(q.g<q.p)==0
rows=[]
def evaluate(W):
 # All disjoint quadruples, full budget
 n=len(W);a=np.repeat(np.eye(n//4,dtype=bool),4,axis=1)
 F=[];U=[];D=[]
 for t in np.unique(W):
    e=W>t;s=a.copy()
    while True:
        z=s|(s@e)
        if (s==z).all():break
        s=z
    costs=4+(e&~a.repeat(4,0)).sum(1).reshape(-1,4)
    pen=np.array([1,2,4])[:,None]*t
    F.append(s.sum(1)+pen);U.append(costs.max(1)+pen);D.append(costs+pen[:,:,None])
 fixed=np.min(F,axis=0);uniform=np.min(U,axis=0);opt=np.min(D,axis=0).max(2)
 assert (opt<=uniform).all() and (uniform<=fixed).all()
 return F[0][0],U[0][0],fixed,uniform,opt
for name,S,Y,_,_ in panels(10):
 for j in range(16):
    sl=slice(64*j,64*j+64);y=Y[sl].astype(int)
    d=contrasts(S[:,sl],[(i,i+1) for i in range(0,20,2)])
    p=y.sum();v=1-2*y;u=d@y;h=d*v
    for b in (0,5,10,20,50):
        initial=500*u>b*p*(64-p)
        t=p+v
        stable=((500*(u[:,None]+h)>b*t*(64-t))==initial[:,None]).all(1)
        t=p+v[:,None]+v
        change=(500*(u[:,None,None]+h[:,:,None]+h[:,None,:])>b*t*(64-t))!=initial[:,None,None]
        for tag,weights in [('unit',np.ones(10,int)),('ordered',np.arange(1,11))]:
            W=((weights*stable)@change.reshape(10,-1)).reshape(64,64);np.fill_diagonal(W,0)
            f,a,F,U,D=evaluate(W)
            for i,lam in enumerate([1,2,4]):
                rows.append([name,j,b,tag,lam,int(stable.sum()),sum(f>a),sum(F[i]>D[i]),sum(U[i]>D[i]),sum(F[i]-D[i]),sum(U[i]-D[i])])
x=pd.DataFrame(rows,columns='panel block margin weights penalty stable strict_zero strict_fixed strict_uniform saving_fixed saving_uniform'.split())
x.to_csv(out/'field.csv',index=False)
assert len(x)==17280
print(x[x.penalty==1].groupby(['margin','weights'])[['strict_zero','strict_fixed','strict_uniform','saving_fixed','saving_uniform']].sum().to_string())
print(x[x.margin==10].groupby(['weights','penalty'])[['strict_fixed','strict_uniform','saving_fixed','saving_uniform']].sum().to_string())
print('PASS',len(x)*16,'panel-group settings, reusing records')
