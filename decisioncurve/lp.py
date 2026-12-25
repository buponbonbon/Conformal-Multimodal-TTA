"""Independently form point and right-limit constraints. Check integer optimum against LP."""
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from pathlib import Path
import sys
def lp(B,A,y,r,L,H,fixed):
 n=len(B)
 vals=sorted({L,H}|{t for t in B+A if L<t<H})
 # Use distinct threshold points and limits immediately after each point.
 bb,aa=np.array(B),np.array(A)
 true=np.array(y)
 cons={}; margins=[]
 for v in vals:
  t=F(v)
  for after in ([False,True] if t<H else [False]):
   if t==L or t==H:
    b=np.array([F(x)>t if after else F(x)>=t for x in B])
    a=np.array([F(x)>t if after else F(x)>=t for x in A])
   else:
    b=bb>v if after else bb>=v
    a=aa>v if after else aa>=v
   d=b.astype(int)-a
   # At an open left end equality is admissible. Derive from the net benefit of all historical answers.
   good=np.flatnonzero(d*(2*true-1)>0)
   base=int(d@true)-t*int(d.sum())-n*(1-t)/100
   from math import ceil,floor
   # base minus omitted favorable rows minus r must be positive (weak for a limit).
   requirement=len(good)+r-(floor(base) if after else ceil(base)-1)
   if requirement>len(good):return None,None
   k=tuple(good)
   cons[k]=max(cons.get(k,0),requirement)
 idx=sorted(set(i for g in cons for i in g))
 lookup={v:i for i,v in enumerate(idx)}
 rows=[];cols=[]
 for j,g in enumerate(cons):
  rows.extend([j]*len(g));cols.extend(lookup[i] for i in g)
 M=csr_matrix((-np.ones(len(cols)),(rows,cols)),shape=(len(cons),len(idx)))
 def solve(f):
  obj=np.array([0. if i in f else 1. for i in idx])
  res=linprog(obj,A_ub=M,b_ub=-np.array(list(cons.values())),bounds=(0,1),method='highs',options={'threads':1})
  assert res.success and abs(res.fun-round(res.fun))<1e-6
  return len(f)+round(res.fun)
 return solve(set()),solve(set(fixed)) if fixed else None

src=Path('decisioncurve/panel.py').read_text()
src=src.replace('rows.append([*key','''assert lp(B,A,y,r,L,H,S)==(len(s) if s else None,len(z) if z else None)
  rows.append([*key''')
exec(src)
assert sorted((out/'panel.csv').read_text().splitlines())==sorted(Path('results/E112/panel.csv').read_text().splitlines())
print('all matched')
