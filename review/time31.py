# RUN 549 Frozen holdback replay of observed human response times and conditional verification.
import sys,hashlib,urllib.request
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import rankdata
def data():
 p=Path('/tmp/ch.zip')
 if not p.exists():urllib.request.urlretrieve('https://raw.githubusercontent.com/jcpeterson/cifar-10h/master/data/cifar10h-raw.zip',p)
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='4b0283f9b2ae72a616eeb4a2a38474cc2a238eb041bfb8df5ead3a8a47f35aa3'
 key='cifar10_test_test_idx'
 df=pd.read_csv(p).query('is_attn_check==0 and reaction_time>0').sort_values([key,'annotator_id','trial_index']).drop_duplicates([key,'annotator_id'])
 df=df[df.groupby(key)[key].transform('size')>=24].groupby(key).head(24)
 ids=np.random.default_rng(549).permutation(len(df)//24)
 def get(k):return df[k].to_numpy().reshape(-1,24)[ids]
 v=get('chosen_label');v=((v>=2)&(v<=7)).astype(int);t=get('reaction_time')
 print('eligible',len(v))
 for j in range(len(ids)//64):
    sl=slice(64*j,64*j+64)
    x=v[sl];s=np.array([x[:,i:i+5].sum(1) if k==0 else x[:,i+5:i+8].sum(1) for i in range(10) for k in range(2)])
    yield s,x[:,22],x[:,23],np.median(t[sl,:20],axis=1),t[sl,23]
def graph(s,y):
 r=(2*rankdata(s,axis=1)).astype(int)
 d=r[::2]-r[1::2];p=y.sum();v=1-2*y;u=d@y;h=d*v
 initial=50*u>p*(64-p)
 t=p+v
 stable=((50*(u[:,None]+h)>t*(64-t))==initial[:,None]).all(1)
 t=p+v[:,None]+v
 change=(50*(u[:,None,None]+h[:,:,None]+h[:,None,:])>t*(64-t))!=initial[:,None,None]
 E=change[stable].any(0);np.fill_diagonal(E,False)
 return stable,E
def plans(E):
 a=np.arange(64)<4;f=a.copy()
 while (E[f].any(0)&~f).any():f|=E[f].any(0)
 return f,np.vstack([a,a|E[:4]])
def run(graph,plans):
 rows=[]
 for j,(s,y,z,c,t) in enumerate(data()):
    stable,E=graph(s,y)
    f,P=plans(E)
    assert not E[f][:,~f].any() and not P[:,~f].any()
    for i in range(4):assert not E[i,~P[i+1]].any()
    diff=z!=y;idx=np.flatnonzero(diff[:4])
    a=P[1+idx[0] if len(idx)==1 else 0]
    for m in [f,a]:
        if sum(diff[m])==1:assert not E[diff&m][:,~m].any()
    rows.append([j,int(stable.sum()),int(E.sum()//2),sum(f),sum(a),P.sum(1).max(),sum(diff[:4]),sum(diff[f]),sum(diff[a]),f@c,(P@c).max(),f@t,a@t,(P@t).max()])
 x=pd.DataFrame(rows,columns='block stable edges fixed adaptive largest mandatoryChanges fixedChanges adaptiveChanges fixedPred adaptivePred fixedTime adaptiveTime worstTime'.split())
 x['ratio']=np.maximum(x.fixedTime/x.fixedPred,x.worstTime/x.adaptivePred)
 q=sorted(x.ratio[:50])[45];u=x.iloc[50:]
 print('q',q,'test',len(u),'empty',sum(u.stable==0),'changed mandatory',sum(u.mandatoryChanges>0),'followup',sum(u.adaptive>4))
 print(u.sum().to_string())
 for name,m in [('raw',1),('adjusted',q)]:
    print(name,'both',sum(u.ratio<=m),'median slack ms',np.median(m*u.fixedPred-u.fixedTime),np.median(m*u.adaptivePred-u.worstTime))
 print('withheld fixed,adaptive',sum(u.fixedChanges>1),sum(u.adaptiveChanges>1))
 print('strict time',sum(u.adaptiveTime<u.fixedTime),'saving',1-u.adaptiveTime.sum()/u.fixedTime.sum(),'worst strict',sum(u.worstTime<u.fixedTime),'worst saving',1-u.worstTime.sum()/u.fixedTime.sum())
 print('time gate',u.adaptiveTime.sum()<.9*u.fixedTime.sum() and (u.adaptiveTime<u.fixedTime).mean()>.25,'coverage gate',(u.ratio<=q).mean()>=.9)
 return x
if __name__=='__main__':run(graph,plans).to_csv('results/E'+sys.argv[1]+'/time.csv',index=False)
