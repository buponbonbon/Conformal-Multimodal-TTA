from scipy.optimize import linprog
import numpy as np
Q=10**8
def separate(data,M,B):
    a,t,c=data
    ids=np.flatnonzero(M&(t>0))
    if not len(ids) or not len(c):return [],0
    # Continuous purchase cover. Only its suggested prices are used.
    a=np.minimum(a[ids],t[ids,None])
    b=a/t[ids,None]
    res=linprog(c,A_ub=-b,b_ub=-np.ones(len(ids)),bounds=(0,1),method='highs')
    if not res.success:return [],0
    w=[max(0,round(-float(x)*Q)) for x in res.ineqlin.marginals]
    # Verify using upward-rounded recovery and Python integers.
    R=(a*Q+t[ids,None]-1)//t[ids,None]
    val=sum(w)*Q
    for i,price in enumerate(c):
        v=sum(k*int(z) for k,z in zip(w,R[:,i]))
        val-=max(0,v-int(price)*Q*Q)
    return list(zip(ids.tolist(),w)),val//(Q*Q)
