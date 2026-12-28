"""Witness-producing robust paired-rank oracle. Exact Python integers."""
from itertools import accumulate
from bisect import bisect_left
def extreme(row,y,selected,e,sign):
    n=len(y)
    if not (len(row)==len(selected)==n and sign in (1,-1) and type(e)==int and 0<=e<=n):
        raise ValueError('invalid shape or radius')
    if not all(v in (0,1) for v in y) or not all(v in (0,1) for v in selected):raise ValueError('nonbinary input')
    D=[sign*int(a) for a in row]
    plus=[];minus=[];hidden=[]
    for i,fixed in enumerate(selected):
        if not fixed:hidden.append(i)
        elif y[i]:minus.append(i)
        else:plus.append(i)
    p=len(minus)
    def prefix(ids,direction):
        ids.sort(key=lambda i:direction*D[i])
        return list(accumulate((direction*D[i] for i in ids),initial=0))
    a=prefix(plus,1);c=prefix(minus,-1);h=prefix(hidden,1)
    # Decreasing slopes. Remove a middle line when its left breakpoint
    # is no smaller than its right breakpoint. No rational division.
    lines=[]
    for t in (range(len(h)-1,-1,-1) if sign==1 else range(len(h))):
        m=2*sign*t
        q=50*h[t]+sign*t*(t-n)
        while len(lines)>=2:
            u,v,_=lines[-2];w,z,_=lines[-1]
            if (z-v)*(w-m)<(q-z)*(u-w):break
            lines.pop()
        lines.append((m,q,t))
    k=0;best=None
    for shift in range(-min(e,p),min(e,len(plus))+1):
        left=max(0,-shift)
        right=min((e-shift)//2,p,len(plus)-shift)
        # Sorted marginal costs imply a discrete convex objective in removals.
        while left<right:
            mid=(left+right)//2
            if a[mid+shift+1]-a[mid+shift]+c[mid+1]-c[mid]<0:left=mid+1
            else:right=mid
        j=left;i=j+shift;b=p+shift
        while k+1<len(lines) and (lines[k][0]-lines[k+1][0])*b>=lines[k+1][1]-lines[k][1]:
            k+=1
        m,q,t=lines[k]
        value=50*(-c[-1]+a[i]+c[j])-sign*b*(n-b)+m*b+q
        if best is None or value<best[0]:best=(value,i,j,t)
    value,i,j,t=best
    z=[0]*n
    for idx in minus[j:]+plus[:i]+hidden[:t]:z[idx]=1
    return sign*value,z
