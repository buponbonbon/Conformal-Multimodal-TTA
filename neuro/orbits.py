"""Exact probability of detecting robust failure. Classes are interchangeable rows."""
from functools import cache
from math import comb,prod
from time import perf_counter
import csv,sys
def plan(sizes,quarters,success):
    @cache
    def anypass(lo,hi):
        for i,(a,b) in enumerate(zip(lo,hi)):
            if a<b:
                return any(anypass(lo[:i]+(j,)+lo[i+1:],hi[:i]+(j,)+hi[i+1:]) for j in range(a,b+1))
        return success(lo)
    @cache
    def value(lo,hi,t):
        if not t:return int(not anypass(lo,hi))
        return max(q*value(lo[:i]+(a+1,)+lo[i+1:],hi,t-1)
                   +(4-q)*value(lo,hi[:i]+(b-1,)+hi[i+1:],t-1)
                   for i,(a,b,q) in enumerate(zip(lo,hi,quarters)) if a<b)
    return lambda t:value((0,)*len(sizes),sizes,t),value.cache_info
def reversal(m,x,y):
    # B predicts first m positive, A predicts last m positive, scores binary.
    for u,v in [(x,y),(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
        if not (0<=u<=m and 0<=v<=m):continue
        p=u+v
        if p in (0,2*m) or 100*m*(u-v)<=p*(2*m-p):return False
        if any(100*(a+b)*(u-v)<=a*p+b*m for a,b in [(1,4),(4,1)]):return False
    return True
if __name__=='__main__':
 with open('results/E'+sys.argv[1]+'/scale.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('k q1 q2 budget numerator denominator states ms'.split())
    for n in (8,16,32,64,128):
        m=n//2
        for q in [(2,2),(3,1)]:
            exact,_=plan((1,)*n,(q[0],)*m+(q[1],)*m,lambda z:reversal(m,sum(z[:m]),sum(z[m:])))
            for t in (range(9) if n==8 else [n//2]):
                start=perf_counter()
                solve,stats=plan((m,m),q,lambda z:reversal(m,*z))
                v=solve(t)
                ms=(perf_counter()-start)*1000
                if n==8:assert v==exact(t)
                w.writerow([n,*q,t,v,4**t,stats().currsize,round(ms,3)])
