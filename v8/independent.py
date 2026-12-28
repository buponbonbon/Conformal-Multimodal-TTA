"""V7 shift scan adapted by reserving one shared error for a review flip."""
import numpy as np
def bounds(d,y,s,e,r):
    initial=(s>0)&(y==1)
    def side(sign):
        a=d*sign
        def prefix(group):
            return np.pad(np.sort(group,axis=1).cumsum(1),((0,0),(1,0)))
        add=prefix(a[:,(s==1)&(y==0)])
        remove=prefix(-a[:,(s==1)&(y==1)])
        hidden=prefix(a[:,s==0])
        best=np.full(len(d),2**60,dtype='int64')
        base=a[:,initial].sum(1)
        for delta in range(-r,r+1):
            offset=0
            if delta:
                ids=(s==2)&(y==int(delta<0))
                if not ids.any():continue
                offset=(delta*a[:,ids]).min(1)
            k=e-abs(delta)
            for q in range(-min(k,remove.shape[1]-1),min(k,add.shape[1]-1)+1):
                j=np.arange(max(0,-q),min((k-q)//2,remove.shape[1]-1,add.shape[1]-1-q)+1)
                v=base+offset+(add[:,j+q]+remove[:,j]).min(1)
                t=initial.sum()+q+delta+np.arange(hidden.shape[1])
                best=np.minimum(best,50*v+(50*hidden-sign*t*(len(y)-t)).min(1))
        return sign*best
    return side(1),side(-1)
