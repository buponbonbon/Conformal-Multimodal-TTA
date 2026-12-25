import csv
from pathlib import Path
out=Path('results/E092')
rows=list(csv.reader((out/'panels.csv').open()))[1:]
for d in ['ALL']+sorted(set(r[0] for r in rows)):
 R=[r for r in rows if d=='ALL' or r[0]==d]
 A=[sum(float(x[i]) for x in R) for i in range(3,11)]
 print(d,len(R),*[round(v/len(R)*100,4) for v in [A[2]-A[1],A[5]-A[4],A[4],A[5]]],*A[6:],sum(r[-2:] == ['0','1'] for r in R),sum(r[-2:]==['1','0'] for r in R))
