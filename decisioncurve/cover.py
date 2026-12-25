"""Exact unit-cost paired net benefit. Threshold convention score >= t."""
from fractions import Fraction as F
from bisect import bisect_right
from heapq import heappop,heappush

def cover(B,A,y,r,L=F(1,10),H=F(9,10),delta=F(1,100),fixed=()):
 n=len(y)
 B,A=[list(map(F,z)) for z in (B,A)]
 if not(0<L<=H<1 and delta>=0 and len(A)==len(B)==n>0 and set(y)<={0,1}
        and type(r)==int and r>=0 and all(0<=v<=1 for v in B+A)):raise ValueError('input domain')
 T=sorted({L,H}|{v for v in B+A if L<v<H})
 chosen=set(fixed)
 if not chosen<=set(range(n)):raise ValueError('indices')
 change=[[0,0] for _ in range(len(T)+1)]
 starts=[[] for _ in T]
 for i,(b,a) in enumerate(zip(B,A)):
  l,h=sorted([b,a])
  j,k=bisect_right(T,l),bisect_right(T,h)
  if j==k:continue
  side=int(b<a)
  change[j][side]+=1;change[k][side]-=1
  if y[i]==1-side:starts[j].append((k,i))
 pos=neg=peak=0;active=[];pool=[]
 for j,t in enumerate(T):
  pos+=change[j][0];neg+=change[j][1]
  def bound(x):return x*pos+(1-x)*(neg+n*delta)
  q=int(bound(t))+1
  if j:q=max(q,-(-bound(T[j-1])//1))
  need=r+q;peak=max(peak,need)
  while active and active[0]<=j:heappop(active)
  for k,i in starts[j]:
   if i in chosen:heappush(active,k)
   else:heappush(pool,(-k,i))
  while len(active)<need:
   if not pool or -pool[0][0]<=j:return None,peak
   k,i=heappop(pool);chosen.add(i);heappush(active,-k)
 return sorted(chosen),peak
