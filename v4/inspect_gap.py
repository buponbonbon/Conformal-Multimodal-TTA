# RUN 311 Revalidate E277b. Measure fractional cardinalities for each remaining group using three relaxations, no promotions.
from base import *
for name,s,y,d,old,groups in residual():
    for J in groups:
        D=d[J]
        g,H,h=sandwich(D,y,716)
        sign=verdict(D,y)
        out=[]
        for rhs in (H,h,np.where(sign==1,h,h-1000)):
            ans=linprog(-np.ones(len(y)),A_ub=g,b_ub=rhs,bounds=(0,1),method='highs')
            out.append(round(-ans.fun,4) if ans.success else -1)
        print(name,J,sign.tolist(),out)
print('E277b rechecked. Diagnostic only, r=308')
