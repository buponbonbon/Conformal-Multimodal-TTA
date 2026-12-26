"""Probabilities are exact integer quarters. All queries have unit cost."""
from functools import lru_cache
from math import log2,prod
import numpy as np
from gap_check import order

external=['EC2','EFF','IG','ASR']
def entropy(a,b):
    return sum(-v*log2(v/(a+b)) for v in (a,b) if v)
def scores(l,h):
    # (failure mass, success mass, failure count, success count)
    a,b,c,d=l;e,f,g,h=h
    n=a+b+e+f
    ec=-((a+b)*a*b+(e+f)*e*f)
    purity=(a*a+b*b)/(a+b)+(e*e+f*f)/(e+f)
    ig=-entropy(a,b)-entropy(e,f)
    # ASR: tie of feedback cardinalities. Keep branch zero as B, count mass of branch one.
    asr=e+f+(a*h+e*d)/(d+h)+(b*g+f*c)/(c+g)
    return ec,purity,ig,asr
class Tree:
 def __init__(self,T,P):
    self.t=list(map(int,T)); self.p=list(map(int,P));self.n=len(P);self.full=(1<<self.n)-1
    self.weights=[prod(q if j>>i&1 else 4-q for i,q in enumerate(self.p)) for j in range(len(T))]
    self.total=sum(self.weights);self.fair=all(i==2 for i in P)
    @lru_cache(None)
    def counts(m,v):
        k=self.full^m
        if not k:
            a=self.t[v];w=self.weights[v]
            return (w*(1-a),w*a,1-a,a)
        h=k&-k
        return tuple(x+y for x,y in zip(counts(m|h,v),counts(m|h,v|h)))
    self.counts=counts
 def clear(self):self.counts.cache_clear()
 def prefix(self):
    if not self.fair:return None
    return order(np.asarray(self.t,dtype=bool))
 def plan(self,b,kind,seq=None):
    # Returns STOP mass, actual action tree, total expected-cost numerator, worst depth.
    @lru_cache(None)
    def visit(m,v,left):
        a,s,_,_=self.counts(m,v)
        if not a or not s or left==0:return (a if not s else 0,None,0,0)
        ids=[i for i in range(self.n) if not m>>i&1]
        if seq is not None:ids=[seq[m.bit_count()]]
        elif kind in external:
            vals=[scores(self.counts(m|1<<i,v),self.counts(m|1<<i,v|1<<i))[external.index(kind)] for i in ids]
            ids=[next(i for i,x in zip(ids,vals) if x>=max(vals)-1e-8)]
        best=None
        for i in ids:
            h=1<<i
            L=visit(m|h,v,left-1);H=visit(m|h,v|h,left-1)
            tup=(L[0]+H[0],(i,L[1],H[1]),a+s+L[2]+H[2],1+max(L[3],H[3]))
            value=-tup[2] if kind=='mean' else -tup[3] if kind=='minimax' else tup[0]
            if best is None or value>best[0]:best=value,tup
        return best[1]
    x=visit(0,0,self.n if kind in ['mean','minimax'] else b)
    n=visit.cache_info().currsize
    visit.cache_clear()
    return x[0],x[1],n
 def fixed(self,b):
    best=-1
    for m in range(self.full+1):
        if m.bit_count()!=b:continue
        val=0;v=m
        while True:
            a,s,_,_=self.counts(m,v)
            if not s:val+=a
            if v==0:break
            v=(v-1)&m
        if val>best:best=val;mask=m
    return best,[i for i in range(self.n) if mask>>i&1]
 def play(self,node,j,b):
    v=m=0
    for k in range(b+1):
        a,s,_,_=self.counts(m,v)
        if not a or not s:
            assert self.t[j]==int(not a)
            return int(not s),k
        if k==b:return 0,k
        i,l,h=node
        m|=1<<i;v=j&m;node=h if j>>i&1 else l
 def mass(self,node,b):
    return sum(w*self.play(node,j,b)[0] for j,w in enumerate(self.weights))
