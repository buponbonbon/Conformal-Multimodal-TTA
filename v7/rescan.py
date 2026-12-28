"""Independent shift scan. 'uncertain' allows one extra disagreement on confirmed labels."""
import numpy as np
def bounds(D,y,state,e,uncertain=False):
    n=len(y);fixed=state==2;plus=(state==1)&(y==0);minus=(state==1)&(y==1)
    initial=(state>0)&(y==1)
    def side(sign):
        A=D*sign
        def prefix(X):return np.pad(np.sort(X,axis=1).cumsum(1),((0,0),(1,0)))
        add=prefix(A[:,plus]);remove=prefix(-A[:,minus]);hidden=prefix(A[:,state==0])
        base=A[:,initial].sum(1)
        scenarios=[(0,0)]
        if uncertain:
            for delta in (1,-1):
                ids=fixed&(y==int(delta<0))
                if ids.any():scenarios.append((delta,(delta*A[:,ids]).min(1)))
        answer=np.full(len(D),2**60,dtype='int64')
        for q in range(-min(e,int(minus.sum())),min(e,int(plus.sum()))+1):
            j=np.arange(max(0,-q),min((e-q)//2,remove.shape[1]-1,add.shape[1]-1-q)+1)
            visible=base+(add[:,j+q]+remove[:,j]).min(1)
            for delta,offset in scenarios:
                t=initial.sum()+q+delta+np.arange(hidden.shape[1])
                answer=np.minimum(answer,50*(visible+offset)+(50*hidden-sign*t*(n-t)).min(1))
        return sign*answer
    return side(1),side(-1)
