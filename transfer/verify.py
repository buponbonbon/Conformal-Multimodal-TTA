import numpy as np
from pathlib import Path
def check_negative(D,y,row):
 n=len(y)
 rmax=row['limit']*row['bp']//10000
 need=np.full((2,rmax+1),n+1)
 for j,c in enumerate(50*D):
  for t in range(1-n,n):
   p=(n-t)//2
   b=p*(t-n+p)+np.minimum(0,c-t).sum()
   g=np.maximum(0,(2*y-1)*(c-t))
   s=np.r_[0,np.cumsum(np.sort(g)[::-1])]
   need[j]=np.minimum(need[j],np.searchsorted(s,s[:rmax+1]-b))
 # Independent E075 envelope, corner checks by full sort.
 ns=dict(N=n,sign=2*y-1,np=np)
 src=Path('review/certificate.py').read_text()
 exec(src[src.index('def envelope'):src.index('def check')],ns)
 for item in row.get('trace',[]):
  k,r=item['k'],item['r']
  def walk(rect,T):
   if type(T)==int:
    assert 0<=T<=10000
    U,V=[ns['envelope'](c,*s,r) for c,s in zip(50*D,rect)]
    for a,x in U:
     for b,z in V:
      assert T*a+(10000-T)*b+np.sort(T*x+(10000-T)*z)[-k:].sum()<0
   else:
    (l,h),(u,v)=rect
    i=int(h-l<v-u)
    lo,hi=rect[i]
    m=(lo+hi)//2
    assert lo<hi and len(T)==2
    for j,s in enumerate([(lo,m),(m+1,hi)]):
     child=rect.copy();child[i]=s;walk(child,T[j])
  walk([(1-n,n-1)]*2,item['tree'])
 for k in range(1,row['limit']+1):
  r=k*row['bp']//10000
  assert k<max(need[:,r]) or any(q['k']>=k and q['r']<=r for q in row.get('trace',[]))
