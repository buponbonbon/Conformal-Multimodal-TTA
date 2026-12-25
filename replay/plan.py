import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,'review')
import audit
y,D=audit.rsna(True)
n=len(y)
C=50*np.array(D,dtype=np.int64)
best=0
# Evaluate every prefix and cap together. Subtracting global top r is conservative.
for a in range(11700,14601,200):
 for b in range(13200,14801,200):
  t=np.array([a,b])[:,None]
  p=(n-t)//2
  g=np.maximum(0,(C-t)*(2*np.array(y)-1))
  base=p*(t-n+p)+np.minimum(C-t,0).sum(axis=1,keepdims=True)
  target=np.cumsum(np.sort(g,axis=1)[:,::-1][:,:285],axis=1)-base
  for w in range(30,231,5):
   order=np.argsort(-(w*g[0]+(1000-w)*g[1]),kind='stable')
   prefix=np.cumsum(g[:,order],axis=1)
   k=1+np.maximum(*[np.searchsorted(v,s,side='right') for v,s in zip(prefix,target)])
   ratios=np.arange(2,287)/k
   i=int(np.argmax(ratios))
   if ratios[i]>best:
    best=float(ratios[i])
    row=dict(a=a,b=b,w=w,r=i+1,k=int(k[i]),ratio=best)
    S=set(order[:k[i]])
state=[v if i in S else -1 for i,v in enumerate(y)]
row['minima']=[audit.margin(d,state,row['r'],1,100)//2 for d in D]
print(row)
out=Path('results')/sys.argv[1]
out.mkdir()
(out/'plan.json').write_text(json.dumps(row,indent=2)+'\n')
assert min(row['minima'])>0
