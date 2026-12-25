from deadline import *
from oracle import brute
rng=np.random.default_rng(14101)
Z7=bits[:128,:7]
nchecks=0
for trial in range(40):
 B,A=rng.integers(0,5,(2,7))/4
 B[0]=A[1]=1
 g=2*(B>=.5)+(A>=.5)
 d=rankdata(B)-rankdata(A)
 for r in range(8):
    a,f=brute(B,A,Z7,r)
    win=np.where(a&f)[0]
    if not len(win):continue
    for fees in [np.ones(7,int),rng.choice([1,2,4],7)]:
        price=Z7@fees
        for j in np.where(~(a&f))[0]:
            cert=(((win^j)[:,None]&np.arange(128))!=0).all(0)
            prefix=cert.copy()
            for x,y in itertools.combinations(range(7),2):
                if (g[x],fees[x],Z7[j,x])!=(g[y],fees[y],Z7[j,y]):continue
                if (d[x]-d[y])*(2*int(Z7[j,x])-1)>0:x,y=y,x
                prefix&=Z7[:,x]>=Z7[:,y]
            assert price[prefix].min()==price[cert].min()
            nchecks+=1
(out/'prefix.txt').write_text(str(nchecks)+' exact price checks on nontrivial STOP tables\n')
src=Path('neuro/policy.py').read_text()
with (out/'frontier.csv').open('w') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow('seed data rival cap type budget adaptive fixed'.split())
 for seed in range(13701,13704):
    exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
    for name,scores,Z,y,orders in tables(False):
        j=sum(int(x)<<i for i,x in enumerate(y))
        hidden=[int(np.where(Z[0]!=Z[1<<i])[0][0]) for i in range(N)]
        fees=np.random.default_rng(seed).choice([1,2,4],size=100)[hidden].tolist()
        for i in [1,2]:
            if min(scores[0].max(),scores[i].max())<.5:continue
            for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                if T.all() or not T.any():continue
                for tag,c in [('C',[1]*N),('E',fees),('stress',[4,4,2,2,1,1,1,1])]:
                    for b in range(sum(c)+1):
                        a,f=solve(T,j,c,b)[1:3]
                        w.writerow([seed,name,i,r,tag,b,a,f])
        file.flush()
