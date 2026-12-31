# RUN 474 Frozen B+ diagnostic on two bundled sklearn tasks and three new seeds.
from confirm18 import *
from sklearn.datasets import load_breast_cancer,load_digits
rows=[]
for name,load in [('breast',load_breast_cancer),('digits',load_digits)]:
    X,y=load(return_X_y=True)
    for seed in [2001,2002,2003]:
        S,z=fit(pd.DataFrame(X),y%2,seed)
        for a,b in cases(S,z,seed):
            args=a.d,a.o,a.c,a.e,a.r
            f,g=[check(k(*args),b,z,'B')[0] for k in (Tail,Strong)]
            rows.append([name,seed,a.e,a.r,b,f,g])
x=pd.DataFrame(rows,columns='source seed e r budget pf bp'.split())
x.to_csv(Path('results/E'+sys.argv[1])/'cells.csv',index=False)
assert len(x)==72 and min(x.bp-x.pf)>=0
print(x.groupby(['source','seed'])[['pf','bp']].sum().to_csv().strip())
print('PASS 72 checks, wins',sum(x.bp>x.pf),'ties',sum(x.bp==x.pf),'extra',sum(x.bp-x.pf))
