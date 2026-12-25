from pathlib import Path
from fractions import Fraction as F
import json
# Search small feasible aggregate tables with a strict interior failure.
for n in range(3,401):
 for p in range(1,n):
  for B in range(1,n+1):
   for A in range(1,B):
    if not (p<A or B<p):continue
    for y in range(max(1,A+p-n),min(A,p)+1):
     # Minimum T_B passing the three grid inequalities.
     x=max(B+p-n,1+max(((u*p+v*B)*(100*(u+v)*y+u*p+v*A))//(100*(u+v)*(u*p+v*A)) for u,v in [(1,4),(1,1),(4,1)]))
     if x>min(p,B):continue
     a=100*p*(x-y)-p*p
     b=100*(p*(x-y)+x*A-y*B)-p*(A+B)
     c=100*(x*A-y*B)-A*B
     if a>0 and -2*b>a and -b<8*a and 4*a*c<=b*b:
      s=F(-b,2*a)
      def gap(t):return (1+t)*(F(x)/(B+t*p)-F(y)/(A+t*p))
      d=dict(n=n,p=p,B=B,A=A,TP_B=x,TP_A=y,s=str(s),gaps=[str(gap(t)) for t in [F(1,4),F(1),F(4),s]])
      print(d)
      Path('results/E098/example.json').write_text(json.dumps(d,indent=2)+'\n')
      quit()
