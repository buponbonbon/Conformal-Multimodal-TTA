"""Adverse rank extrema using one hidden scan per net shift of visible positives."""
import numpy as np
def bounds(D,y,S,e):
    n=len(y)
    assert 0<=e<=n and S.dtype==bool and len(S)==n
    ones=S&(y==1)
    zeros=S&(y==0)
    def side(direction):
        def prefix(X):
            return np.pad(np.sort(X,axis=1).cumsum(1),((0,0),(1,0)))
        A=direction*D
        add=prefix(A[:,zeros])
        remove=prefix(-A[:,ones])
        hidden=prefix(A[:,~S])
        initial=A[:,ones].sum(1)
        answer=np.full(len(D),2**62,dtype=np.int64)
        for shift in range(-min(e,int(ones.sum())),min(e,int(zeros.sum()))+1):
            # i-j=shift, i+j<=e. Optimize visible contribution once.
            j=np.arange(max(0,-shift),min((e-shift)//2,remove.shape[1]-1,add.shape[1]-1-shift)+1)
            visible=initial+(add[:,j+shift]+remove[:,j]).min(1)
            pos=int(ones.sum())+shift+np.arange(hidden.shape[1])
            answer=np.minimum(answer,50*visible+(50*hidden-direction*pos*(n-pos)).min(1))
        return direction*answer
    return side(1),side(-1)
