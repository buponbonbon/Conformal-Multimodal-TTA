"""Exact paired F_beta strict margin test. Input predictions are binary.
Status 1/0 = reviewed answer, -1 = free. u/v = beta squared; margin a/b.
Returns the minimum scaled cross-product slack, not the minimum F gap.
"""
from itertools import product
from collections import Counter
from pathlib import Path
import json,random

def compress(B,A,status):
    if not len(B)==len(A)==len(status) or not sum(B) or not sum(A):
        raise ValueError('equal lengths and positive prediction totals required')
    if not (set(B)|set(A))<={0,1} or not set(status)<={-1,0,1}:raise ValueError('domain')
    return Counter(zip(B,A,status))

def pieces(C,s,mB,mA):
    k=x=y=0
    for i,j in [(0,1)]+([(1,1),(0,0)] if mA<mB else [(0,0),(1,1)])+[(1,0)]:
        count=C.get((i,j,s),0)
        if count:
            yield k,k+count,x-i*k,i,y-j*k,j
            k+=count;x+=i*count;y+=j*count
    if not k:yield (0,)*6

def candidates(C,r):
    mB,mA,P,n=[sum(w*f(i,j,s) for (i,j,s),w in C.items()) for f in
        (lambda i,j,s:i,lambda i,j,s:j,lambda i,j,s:s==1,lambda i,j,s:1)]
    if min(mA,mB)<=0 or type(r)!=int or r<0:raise ValueError('profile')
    # At a fixed p, x,y,z count positives in reviewed ones, zeros, free.
    # Fix an endpoint y=L(x,p) then take either integer endpoint of x.
    for X,Y,Z in product(*(pieces(C,s,mB,mA) for s in (1,0,-1))):
        for e in (0,1):
            # Lines encode y = c + d*t + h*x at p=e+2*t.
            low=[(Y[0],0,0),(e-Z[1],2,-1)]
            high=[(Y[1],0,0),(e-Z[0],2,-1),(r-P,0,1)]
            for c,d,h in low+high:
                L=[(X[0],0)];H=[(X[1],0)]
                # Constraints a*x <= b + g*t.
                inequalities=[(q-h,c-l,d-j) for l,j,q in low]+[(h-q,l-c,j-d) for l,j,q in high]
                for a,b,g in inequalities:
                    if a>0:H.append((b//a,g//a))
                    elif a<0:L.append((-((-b)//a),g//a))
                for x,dx in set(L+H):
                    l=0;u=(n-e)//2
                    for a,b,g in inequalities+[(1,X[1],0),(-1,-X[0],0)]:
                        D=a*dx-g;N=b-a*x
                        if D>0:u=min(u,N//D)
                        elif D<0:l=max(l,-((-N)//D))
                        elif N<0:u=-1
                        if l>u:break
                    if l>u:continue
                    y=c+h*x;dy=d+h*dx
                    z=e-x-y;dz=2-dx-dy
                    def cnt(i):
                        return (X[i]+Y[i]+Z[i]+X[i+1]*x+Y[i+1]*y+Z[i+1]*z,
                                X[i+1]*dx+Y[i+1]*dy+Z[i+1]*dz)
                    yield l,u,e,cnt(2),cnt(4),mB,mA

def slack(paths,u=1,v=1,a=1,b=100):
    if not all(type(w)==int for w in (u,v,a,b)) or min(u,v,b)<=0 or a<0:raise ValueError('rational parameters')
    ans=None
    for l,h,e,(i,j),(k,m),B,A in paths:
        def f(t):
            p=e+2*t
            U=u*p+v*B;V=u*p+v*A
            return b*(u+v)*((i+j*t)*V-(k+m*t)*U)-a*U*V
        val=min(f(l),f(h))
        if h>l+1:
            w=f(0);q=(f(2)-2*f(1)+w)//2
            if q>0:
                t=(w+q-f(1))//(2*q)
                for s in (t,t+1):
                    if l<=s<=h:val=min(val,f(s))
        ans=val if ans is None else min(ans,val)
    if ans is None:raise ValueError('no valid path')
    return ans

if __name__=='__main__':
    rand=random.Random(9401);n=6;checks=0;passed=0
    params=[(1,4),(1,1),(4,1)]
    for _ in range(12):
        B=[1]+[rand.randrange(2) for i in range(n-1)]
        A=[rand.randrange(2) for i in range(n-1)]+[1]
        T=[]
        for z in product(range(2),repeat=n):
            def tp(c):return sum(a*b for a,b in zip(c,z))
            def score(u,v):
                U=u*sum(z)+v*sum(B);V=u*sum(z)+v*sum(A)
                return 100*(u+v)*(tp(B)*V-tp(A)*U)-U*V
            T.append((z,[score(*par) for par in params]))
        for s in product([-1,0,1],repeat=n):
            C=compress(B,A,s)
            ref=[(sum(a>=0 and a!=b for a,b in zip(s,z)),vals) for z,vals in T]
            cache={}
            for r in range(n+1):
                cap=min(r,n-s.count(-1))
                if cap not in cache:
                    paths=set(candidates(C,cap))
                    cache[cap]=[slack(paths,*par) for par in params]
                expect=[min(v[i] for h,v in ref if h<=r) for i in range(3)]
                assert cache[cap]==expect,(s,r,C,cache[cap],expect)
                checks+=3;passed+=sum(x>0 for x in expect)
    result=dict(checks=checks,strict=passed)
    print(result)
    Path('results/E094/summary.json').write_text(json.dumps(result)+'\n')
