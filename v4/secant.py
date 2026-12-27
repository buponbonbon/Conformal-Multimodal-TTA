"""Integer certificates for tightening prevalence uncertainty."""
from base import *

UNIT=10**9
def initial(D,y,b):
    G,H,h=sandwich(D,y,b)
    signs=verdict(D,y)
    # Flip every hidden row with strictly positive rank loss. For PASS
    # g.x <= h + (q.x)^2, where q counts the net change up to sign.
    q=(G>0)*(2*y-1)
    return G,H,h,q,signs

def prove(D,y,b,rounds=4):
    A,R,h,q,s=initial(D,y,b)
    n=len(y);r=n-b
    bounds=[(-r,r)]*len(s)
    steps=[]
    def weights(v):
        return np.maximum(0,np.rint(v*UNIT)).astype(np.int64)
    def sparse(w):
        return [[int(j),int(w[j])] for j in np.flatnonzero(w)]
    for iteration in range(rounds+1):
        opt=linprog(-np.ones(n),A_ub=A,b_ub=R,bounds=(0,1))
        if not opt.success:return
        if -opt.fun<r:
            w=weights(-opt.ineqlin.marginals)
            if np.sort(w@A)[:r].sum()>w@R:
                return [steps,sparse(w)]
        if iteration==rounds:return
        adds=[];rhs=[];log=[]
        for j in np.flatnonzero(s>0):
            endpoints=[]
            for side in (-1,1):
                c=side*q[j]
                lp=linprog(c,A_ub=A,b_ub=R,A_eq=np.ones((1,n)),b_eq=[r],bounds=(0,1))
                if not lp.success:return
                w=weights(-lp.ineqlin.marginals)
                low=int(np.sort(w@A+UNIT*c)[:r].sum()-w@R)
                endpoints.append((-(-low//UNIT),sparse(w)))
            u,l=-endpoints[0][0],endpoints[1][0]
            if l>u:return
            if bounds[j]==(l,u):continue
            bounds[j]=(l,u)
            adds.append(A[j]-(l+u)*q[j]);rhs.append(int(h[j])-l*u)
            log.append([int(j),endpoints[0][1],endpoints[1][1]])
        if not adds:return
        A=np.vstack((A,adds));R=np.r_[R,rhs]
        steps.append(log)

# RUN 312 Integer secant closure, up to four passes, same 12 residual groups. Independent replay required before accepting.
if __name__=='__main__':
    from time import perf_counter
    t=perf_counter()
    closed=[33,32];proofs={}
    for name,s,y,d,obj,groups in residual():
        if not groups:continue
        proofs[name]=[]
        for J in groups:
            proof=prove(d[J],y,716)
            if proof is not None:proofs[name].append([J,proof])
        print(name,len(proofs[name]),len(groups),round(perf_counter()-t,3))
        if len(proofs[name])==len(groups):closed[len(d)//10-1]+=1
    Path('results/E312/proofs.json').write_text(json.dumps(proofs,separators=(',',':')))
    print('Proposed exact',*closed,'pending independent check')
