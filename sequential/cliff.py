from pilot import margins
from functools import lru_cache
from pathlib import Path
import random,json
def solve(M,k):
 N=len(M);n=N.bit_length()-1
 full=[all(M[z^b]>0 for b in [0]+[1<<j for j in range(n)]) for z in range(N)]
 @lru_cache(None)
 def good(mask,x):
  return all(M[z]>0 for z in range(N) if z&mask==x)
 actions={}
 @lru_cache(None)
 def dp(mask,x):
  if mask.bit_count()==k:
   return sum(not full[z] for z in range(N) if z&mask==x) if good(mask,x) else 0
  v,i=max((dp(mask|1<<i,x)+dp(mask|1<<i,x|1<<i),i) for i in range(n) if not mask>>i&1)
  actions[mask,x]=i
  return v
 adaptive=dp(0,0)
 fixed=max(sum(not full[z] and good(m,z&m) for z in range(N)) for m in range(N) if m.bit_count()==k)
 oracle=sum(not full[z] and any(good(m,z&m) for m in range(N) if m.bit_count()==k) for z in range(N))
 # Independent all-depth recursion permitting stops after any answer.
 @lru_cache(None)
 def free(m,x):
  cap=int(m.bit_count()>k)
  if all(v>0 for z,v in enumerate(M) if ((z^x)&m).bit_count()<=cap):return 1<<(n-m.bit_count())
  return max((free(m|1<<i,x)+free(m|1<<i,x|1<<i) for i in range(n) if not m>>i&1),default=0)
 assert free(0,0)==sum(full)+adaptive
 paths=0
 for z in range(N):
  m=0
  while m.bit_count()<k:m|=1<<actions[m,z&m]
  paths+=good(m,z&m) or full[z]
 assert paths==sum(full)+adaptive and fixed<=adaptive<=oracle
 return [sum(full),fixed,adaptive,oracle]
if __name__=='__main__':
 rng=random.Random(9101)
 rows=[]
 for j in range(60):
  M=margins([rng.sample(range(7),7) for _ in range(3)])
  for k in (4,5):rows.append([j,k,*solve(M,k)])
 Path('results/E091/data.json').write_text(json.dumps(rows)+'\n')
 for k in [4,5]:
  R=[r for r in rows if r[1]==k]
  print(k,[sum(t) for t in list(zip(*R))[2:]],sum(r[4]>r[3] for r in R))
