"""Identity test independent of parity optimization. Includes tiny exhaustive group tables."""
import itertools
def correction(B,A,s,r,u,v):
 T=[np.where(s==i)[0] for i in (1,0,-1)]
 P,N,F=map(len,T)
 ans=None
 for a in range(min(P,r)+1):
  for b in range(min(N,r-a)+1):
   ks=[P-a,b,np.arange(F+1)]
   p=sum(ks);U=u*p+v*int(B.sum());W=u*p+v*int(A.sum())
   loss=0
   for t,k in zip(T,ks):
    h,l=np.bincount(B[t]*2+A[t],minlength=4)[[0,1]]
    d=int((B[t]*A[t]).sum())
    width=np.maximum(0,np.minimum(k-l,d)-np.maximum(0,k-l-h))
    loss+=W*np.maximum(0,k-l-h)-U*np.minimum(k,l+d)+np.minimum(U,W)*width
   q=int((100*(u+v)*loss-U*W).min())
   ans=q if ans is None else min(ans,q)
 return ans
src=__import__('pathlib').Path('metric/study.py').read_text().replace("E095","E097").replace('ref=reference','ref=correction')
exec(src)
assert [r['slack'] for r in t]==[r['slack'] for r in csv.DictReader(open('results/E095/cells.csv'))] and len(t)==1566
tests=0
for h,l,m,d in itertools.product(range(5),repeat=4):
 for U,W in [(1,1),(1,3),(5,2)]:
  vals={}
  for i,j,k,o in itertools.product(*(range(v+1) for v in [h,l,m,d])):
   p=i+j+k+o
   vals[p]=min(vals.get(p,10**9),W*(k+o)-U*(j+o))
  for p,q in vals.items():
   assert q==W*max(0,p-l-h)-U*min(p,l+d)+min(U,W)*max(0,min(p-l,d)-max(0,p-l-h))
   tests+=1
print('group',tests)
# Large count stress without expansion. Multiplication must stay in Python integers.
for scale in [1,10**3,10**9,10**20]:
 C={(i,j,s):scale*(1+i+2*j+3*(s+1)) for i,j,s in itertools.product([0,1],[0,1],[-1,0,1])}
 paths=set(V['candidates'](C,scale))
 q=V['slack'](paths)
 print('scale',scale,len(paths),q)
