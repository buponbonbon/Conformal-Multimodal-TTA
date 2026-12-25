from pathlib import Path
def conditional(B,A,s,r,u,v):
 # force common counts by review group. allow different positive IDs inside each group.
 T=[np.where(s==i)[0] for i in (1,0,-1)]
 P,N,F=map(len,T)
 for a in range(min(r,P)+1):
  for b in range(min(r-a,N)+1):
   counts=[P-a,b,np.arange(F+1)]
   p=sum(counts)
   lower=sum(np.maximum(0,k-len(t)+int(B[t].sum())) for k,t in zip(counts,T))
   upper=sum(np.minimum(k,int(A[t].sum())) for k,t in zip(counts,T))
   U=u*p+v*int(B.sum());W=u*p+v*int(A.sum())
   if (100*(u+v)*(lower*W-upper*U)<=U*W).any():return False
 return True
src=Path('metric/study.py').read_text().replace('E095','E096').replace('sep=separate(B,s,r,u,v,False)-separate(A,s,r,u,v,True)>Fraction(1,100)','sep=conditional(B,A,s,r,u,v)').replace("['separate']","['conditional']").replace("joint separate","joint conditional")
exec(src)
old=list(csv.DictReader(open('results/E095/cells.csv')))
assert len(t)==len(old) and all(x['slack']==y['slack'] and x['conditional']>=y['separate'] for x,y in zip(t,old))
