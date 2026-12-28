"""Integer-only verification of a chain of secant cuts, independent of LP code."""
from itertools import accumulate
def require(ok):
    if not ok:raise ValueError('invalid secant evidence')

def validate(D,y,b,how,proof):
    if how=="rows":
        from portfolio import verdict
        require(len(set(proof))==len(proof)==b and all(type(i)==int and 0<=i<len(y) for i in proof))
        z=y.copy();z[:]=-1;z[proof]=y[proof]
        require(all(verdict(D,z)))
        return True
    require(how=="cut")
    n=len(y);r=n-b;p=sum(map(int,y))
    A=[];R=[];slack=[];Q=[];sign=[]
    for row in D:
        signed=50*sum(int(v)*int(t) for v,t in zip(row,y))-p*(n-p)
        s=1 if signed>0 else -1
        h=abs(signed)-int(s==1)
        g=[max(0,s*(50*int(v)+2*p-n)*(2*int(t)-1)) for v,t in zip(row,y)]
        bound=0
        if s>0:
            for t in (0,1):
                vals=sorted(v for v,z in zip(g,y) if v and z==t)[:r]
                for j,total in enumerate(accumulate(vals),1):
                    if total-j*j<=h:bound=max(bound,j)
        A.append(g);R.append(h+bound**2);slack.append(h);sign.append(s)
        Q.append([2*int(t)-1 if v else 0 for t,v in zip(y,g)])
    def minimum(w,c=None):
        a=[0]*n if c is None else c.copy()
        rhs=0
        for j,v in w:
            require(type(j)==type(v)==int and 0<=j<len(A) and v>0)
            rhs+=v*R[j]
            a=[x+v*z for x,z in zip(a,A[j])]
        return sum(sorted(a)[:r])-rhs
    tangents,steps,last=proof
    for j,t in tangents:
        require(type(j)==type(t)==int and 0<=j<len(D) and sign[j]<0)
        A.append([max(0,(n-2*p-50*int(v)+2*t)*(2*int(a)-1)) for v,a in zip(D[j],y)])
        R.append(slack[j]+t*t)
    for batch in steps:
        adds=[]
        for j,neg,pos in batch:
            require(type(j)==int and 0<=j<len(D) and sign[j]==1)
            vec=[10**9*q for q in Q[j]]
            u=(-minimum(neg,[-x for x in vec]))//10**9
            l=-((-minimum(pos,vec))//10**9)
            require(l<=u)
            adds.append(([v-(l+u)*q for v,q in zip(A[j],Q[j])],slack[j]-l*u))
        for row,h in adds:A.append(row);R.append(h)
    require(minimum(last)>0)
    return True
