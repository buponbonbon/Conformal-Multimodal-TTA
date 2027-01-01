# RUN 550 Independently enumerate all single and paired flips and reconstruct response windows and terminal batches.
from pathlib import Path
import numpy as np,pandas as pd
from itertools import combinations
from scipy.sparse.csgraph import connected_components
from time31 import graph,plans,data
from queue31 import window,reserve
def verify():
 d=pd.read_csv('/tmp/ch.zip')
 k='cifar10_test_test_idx'
 d=d[(d.is_attn_check==0)&(d.reaction_time>0)].sort_values('trial_index').drop_duplicates([k,'annotator_id']).sort_values([k,'annotator_id'])
 j=d.groupby(k).cumcount();d=d[j<48]
 assert len(d)==480000
 vote=d.chosen_label.between(2,7).to_numpy().reshape(10000,48).astype(int)
 tt=d.reaction_time.to_numpy().reshape(10000,48)
 ii,jj=np.triu_indices(64,1)
 masks=np.zeros((2081,64),bool);masks[1:65]=np.eye(64);masks[65+np.arange(2016),ii]=True;masks[65+np.arange(2016),jj]=True
 for w,(seed,offset,pos,path) in enumerate([(549,0,22,'549/time'),(5492,24,44,'549d/time'),(5493,0,46,'549d/final')]):
    ids=np.random.default_rng(seed).permutation(10000)[:9984].reshape(156,64)
    rows=[]
    for h,(s,y,z,c,t) in enumerate((data if w==0 else window(w==2)['data'])()):
        a=ids[h];v=vote[a,offset:offset+20]
        assert np.array_equal(y,vote[a,pos]) and np.array_equal(z,vote[a,pos+1]) and np.array_equal(t,tt[a,pos+1]) and np.array_equal(c,np.median(tt[a,offset:offset+20],1))
        assert np.array_equal(s,np.array([v[:,j:j+r].sum(1) for i in range(10) for j,r in [(i,5),(i+5,3)]]))
        label=(masks^y.astype(bool)).astype('f');p=label.sum(1)
        q=(2*(s[:,:,None]>s[:,None,:])+(s[:,:,None]==s[:,None,:])).astype('f')
        count=((label@(q[::2]-q[1::2]))*(1-label)).sum(2)
        passed=50*count>p*(64-p)
        stable=(passed[:,1:65]==passed[:,0:1]).all(1)
        E=np.zeros((64,64),bool);E[ii,jj]=(passed[stable,65:]!=passed[stable,:1]).any(0);E|=E.T.copy()
        assert all(np.array_equal(i,j) for i,j in zip((stable,E),graph(s,y)))
        comp=connected_components(E,directed=False)[1]
        f=np.isin(comp,comp[:4]);base=np.arange(64)<4;P=np.stack([base]+[base|E[i] for i in range(4)])
        assert all(np.array_equal(i,j) for i,j in zip((f,P),plans(E)))
        change=np.where(y!=z)[0];m=change[change<4];b=P[1+m[0]] if m.size==1 else base
        for plan in [f,b]:
            flips=(masks&plan).sum(1)<=1
            flips&=(masks&~plan).sum(1)<=1
            if plan is b:flips&=(masks[:,:4]==(y!=z)[:4]).all(1)
            assert (passed[stable][:,flips]==passed[stable,:1]).all()
        rows.append([h,stable.sum(),E.sum()//2,f.sum(),b.sum(),max(P.sum(1)),len(m),f[change].sum(),b[change].sum(),sum(c[f]),max(sum(c[r]) for r in P),sum(t[f]),sum(t[b]),max(sum(t[r]) for r in P)])
    x=pd.read_csv('results/E'+path+'.csv')
    assert np.array_equal(x.values[:,:-1],rows)
    assert np.allclose(x.ratio,np.maximum(x.fixedTime/x.fixedPred,x.worstTime/x.adaptivePred))
    u=x.iloc[50:];print(path,'potential',sum(u.fixed>4),'strict worst',sum(u.fixed>u.largest),'empty both withheld',sum((u.stable==0)&(u.fixedChanges>1)))
    assert reserve(50,len(u))==50
 print('PASS 468 blocks, 973908 label patterns, 3 aggregate tables, no unsafe eligible branch')
if __name__=='__main__':verify()
