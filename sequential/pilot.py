import random,json
from functools import lru_cache
from pathlib import Path
def margins(scores):
 n=len(scores[0])
 def wins(v,z):
  return sum((v[i]>v[j])-(v[i]<v[j]) for i in range(n) if z>>i&1 for j in range(n) if not z>>j&1)
 return [50*(wins(scores[0],z)-max(wins(s,z) for s in scores[1:]))-z.bit_count()*(n-z.bit_count()) for z in range(1<<n)]
def solve(f):
 N=len(f);n=N.bit_length()-1
 mass=[0]*N;action={}
 @lru_cache(None)
 def go(mask,x):
  if mask==N-1:return f[x],0
  best=None
  for i in range(n):
   b=1<<i
   if mask&b:continue
   a,u=go(mask|b,x);c,v=go(mask|b,x|b)
   if a==c and a!=2:
    # Continue visiting all states to count unresolved histories per fixed prefix.
    status=a
   else:status=2
   best=min(best or (N*n,n),(u+v,i))
  if status<2:return status,0
  w=1<<(n-mask.bit_count())
  mass[mask]+=w
  action[mask,x]=best[1]
  return status,w+best[0]
 total=go(0,0)[1]
 cost=[0]*N
 for m in range(N-2,-1,-1):
  cost[m]=mass[m]+min(cost[m|1<<i] for i in range(n) if not m>>i&1)
 check=0
 for z in range(N):
  m=0
  while (m,z&m) in action:
   m|=1<<action[m,z&m];check+=1
  assert go(m,z&m)[0]==f[z]
 assert total==check<=cost[0]
 return total,cost[0]
if __name__=='__main__':
 rng=random.Random(9001);rows=[]
 for j in range(24):
  S=[rng.sample(range(7),7) for _ in range(3)]
  M=margins(S)
  for r in (0,1):
   f=[int(all(v>0 for i,v in enumerate(M) if (z^i).bit_count()<=r)) for z in range(128)]
   rows.append([j,r,sum(f),*solve(f)])
 Path('results/E090/pilot.json').write_text(json.dumps(rows)+'\n')
 for r in (0,1):
  a=[v for v in rows if v[1]==r]
  print(r,sum(x[2]>0 for x in a),sum(x[3] for x in a),sum(x[4] for x in a))
