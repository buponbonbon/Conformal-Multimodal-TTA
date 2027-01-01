# RUN 544c Equalize total loss scale and permute priorities.
import sys,itertools
from pathlib import Path
import pandas as pd,numpy as np
sys.path[:0]=['v3']
from data import panels
from portfolio import contrasts
out=Path('results/E'+sys.argv[1])
rng=np.random.default_rng(544)
costs_list=[('unit',np.full(10,11)),('ordered',2*np.arange(1,11))]+[('shuffle'+str(k),rng.permutation(2*np.arange(1,11))) for k in range(4)]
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
    costs*=11;F.append(s.sum(1)*11+pen);U.append(costs.max(1)+pen);D.append(costs+pen[:,:,None])
 fixed=np.min(F,axis=0);uniform=np.min(U,axis=0);opt=np.min(D,axis=0).max(2)
 assert (opt<=uniform).all() and (uniform<=fixed).all()
 return F[0][0],U[0][0],fixed,uniform,opt
for name,S,Y,_,_ in panels(10):
 for j in range(16):
    sl=slice(64*j,64*j+64);y=Y[sl].astype(int)
    d=contrasts(S[:,sl],[(i,i+1) for i in range(0,20,2)])
    p=y.sum();v=1-2*y;u=d@y;h=d*v
    for b in (10,):
        initial=500*u>b*p*(64-p)
        t=p+v
        stable=((500*(u[:,None]+h)>b*t*(64-t))==initial[:,None]).all(1)
        t=p+v[:,None]+v
        change=(500*(u[:,None,None]+h[:,:,None]+h[:,None,:])>b*t*(64-t))!=initial[:,None,None]
        for tag,weights in costs_list:
            W=((weights*stable)@change.reshape(10,-1)).reshape(64,64);np.fill_diagonal(W,0)
            f,a,F,U,D=evaluate(W)
            for i,lam in enumerate([1,2,4]):
                rows.append([name,j,b,tag,lam,int(stable.sum()),sum(f>a),sum(F[i]>D[i]),sum(U[i]>D[i]),sum(F[i]-D[i]),sum(U[i]-D[i])])
x=pd.DataFrame(rows,columns='panel block margin weights penalty stable strict_zero strict_fixed strict_uniform saving_fixed saving_uniform'.split())
x.to_csv(out/'field.csv',index=False)
assert len(x)==10368
u=x[x.weights=='unit']
base=pd.read_csv('results/E543/field.csv').query("weights=='unit' and margin==10")
for k in ['strict_fixed','strict_uniform','strict_zero']:
 assert np.array_equal(u[k].values,base[k].values)
p=x.groupby(['weights','penalty'])[['strict_fixed','strict_uniform']].sum()
print(p.reset_index().to_string(index=False))
print('PASS matched totals and unit replay. Heterogeneity advantage', 'PASS' if (p.strict_fixed.unstack().drop('unit')>p.strict_fixed.unstack().loc['unit']).all().all() else 'HOLD')
