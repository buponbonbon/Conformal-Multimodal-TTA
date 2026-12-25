"""Verify bounds, decisions and positive witnesses, ignoring ordering diagnostics."""
import sys,json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_frontier import check_negative
sys.path.insert(0,'stress')
from core import passes

def require(cond):
 if not cond:raise ValueError('invalid receipt')
def verify(x,receipt):
 require(__debug__)
 n=len(x['y'])
 require(2<=n<=3000)
 for key in 'yBAC':
  require(type(x[key])==list and len(x[key])==n and all(type(v) in (int,float) and np.isfinite(float(v)) for v in x[key]))
 require(set(x['y'])<={0,1})
 y=np.array(x['y'],int)
 B,A,C=rankdata(np.array([x[k] for k in 'BAC'],float),axis=1)*2
 D=np.array([B-A,B-C],dtype=np.int64)
 F=[]
 for c in 50*D:
  R=np.zeros(n+1,int)
  for t in range(1-n,n):
   p=(n-t)//2
   base=p*(t-n+p)+np.minimum(0,c-t).sum()
   prefix=np.r_[0,np.cumsum(np.sort(np.maximum(0,(2*y-1)*(c-t)))[::-1])]
   R=np.maximum(R,np.searchsorted(prefix,prefix+base,side='right'))
  F.append(R.tolist())
 require(receipt['firstExcludedCaps']==F)
 rows=receipt['rows']
 require(len(rows)==10)
 for row,(limit,bp) in zip(rows,[(l,b) for l in (3*n//4,n) for b in [0,50,100,200,500]]):
  require((row['limit'],row['bp'])==(limit,bp))
  lower=next((k for k in range(1,limit+1) if min(f[k] for f in F)>k*bp//10000),limit+1)
  require(row['lower']==lower)
  if row['status']=='feasible':
   S=row['cases']
   require(all(type(i)==int and 1<=i<=n for i in S))
   require(lower<=len(set(S))==len(S)==row['plan']<=limit)
   mask=np.isin(np.arange(1,n+1),S)
   require(all(passes(d,y,mask,len(S)*bp//10000) for d in D))
  else:
   require(row['plan'] is None and row['cases']==[])
   if row['status']=='unknown':continue
   require(row['status']=='excluded')
   if lower>limit or not all(passes(d,y,np.ones(n,bool),0) for d in D):continue
   for q in row['trace']:
    require(type(q['k'])==type(q['r'])==int and 0<=q['r']<=q['k']<=limit)
   check_negative(D,y,row)
if __name__=='__main__':
 verify(*(json.loads(Path(p).read_text()) for p in sys.argv[1:]))
 print('Verified sizes, caps, lower bounds and decisive claims. Unknown rows make no claim.')
