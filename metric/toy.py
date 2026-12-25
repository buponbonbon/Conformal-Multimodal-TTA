from interval import plan
import random,json
from pathlib import Path
rng=random.Random(9901)
def direct(B,A,y):
 n=len(y);b=[v>=.5 for v in B];a=[v>=.5 for v in A]
 bad=[]
 for z in range(1<<n):
    P=[i for i in range(n) if z>>i&1];p=len(P)
    def wins(c):
        return sum((c[i]>c[j])-(c[i]<c[j]) for i in P for j in range(n) if not z>>j&1)
    auc=50*(wins(B)-wins(A))>p*(n-p)
    def Q(s):
        return 100*(1+s)*(sum(b[i] for i in P)*(sum(a)+p*s)-sum(a[i] for i in P)*(sum(b)+p*s))-(sum(a)+p*s)*(sum(b)+p*s)
    c=Q(0);h=(Q(2)-2*Q(1)+c)//2;g=Q(1)-c-h
    both=h+4*g+16*c>0 and Q(4)>0
    interior=h>0 and h< -2*g and -g<8*h and 4*h*c<=g*g
    assert not (both and interior)
    if not auc or not both:bad.append(z^sum(v<<i for i,v in enumerate(y)))
 return bad
rows=[]
for j in range(90):
 n=8
 B=[1]+[rng.randrange(5)/4 for _ in range(n-1)]
 A=[rng.randrange(5)/4 for _ in range(n-1)]+[1]
 y=[rng.randrange(2) for _ in range(n)] if j%2 else [int(v>=.5) for v in B]
 bad=direct(B,A,y)
 for r in (0,1,2):
    valid=[m for m in range(1<<n) if all((m&t).bit_count()>r for t in bad)]
    result=plan(B,A,y,r)
    assert result['size']==min((m.bit_count() for m in valid),default=None)
    if valid:assert sum(1<<i for i in result['cases']) in valid and result['status']=='optimal'
    else:assert result['status']=='impossible'
    rows.append([j,r,result['size'],result['calls']])
Path('results/E099/toy.json').write_text(json.dumps(rows)+'\n')
print(len(rows),sum(r[2]!=None for r in rows),max(r[3] for r in rows))
