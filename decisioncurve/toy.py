from cover import cover,F
import random,sys,json
from pathlib import Path
rng=random.Random(11101);n=7
stats=[0,0,0]
for trial in range(80):
 B,A=[[rng.randrange(11) for _ in range(n)] for _ in range(2)]
 if trial%2:
  B=[rng.choice([0,1,9,10]) for _ in range(n)]
  A=[10-b for b in B]
 y=[int(b>a) if trial%2 else rng.randrange(2) for b,a in zip(B,A)]
 ref=sum(x<<i for i,x in enumerate(y))
 bad=[]
 for z in range(1<<n):
  def slack(c,t):
   return sum((10*(z>>i&1)-t) for i in range(n) if c[i]>=t)
  def gap(u,t):
   return 100*(sum(((B[i]>=u)-(A[i]>=u))*(10*(z>>i&1)-t) for i in range(n)))-n*(10-t)
  if any(gap(t,t)<=0 or (t>1 and gap(t,t-1)<0) for t in range(1,10)):bad.append(z^ref)
 for r in [0,1,2]:
  feasible=[m for m in range(128) if all((m&v).bit_count()>r for v in bad)]
  for fixed in [[],[0,1]]:
   S,peak=cover([F(v,10) for v in B],[F(v,10) for v in A],y,r,fixed=fixed)
   Q=[m for m in feasible if all(m>>i&1 for i in fixed)]
   if Q:assert sum(1<<i for i in S) in Q and len(S)==min(m.bit_count() for m in Q)
   else:assert S is None
   stats[0]+=1;stats[1]+=int(bool(Q));stats[2]+=int(bool(Q) and not fixed and len(S)>peak)
print(stats)
(Path('results')/sys.argv[1]/'toy.json').write_text(json.dumps(stats)+'\n')
