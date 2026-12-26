from policy import *
from gap_check import order,frontier
src=Path('neuro/policy.py').read_text()
with (out/'states.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('seed data rival cap status ordered gaps'.split())
 for seed in [13701,13702,13703,14701,14702,14703]:
    exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
    for name,scores,Z,y,orders in tables(False):
        for i in [1,2]:
            if min(scores[0].max(),scores[i].max())<.5:
                for r in caps:w.writerow([seed,name,i,r,'invalid','',''])
                continue
            for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                if T.all() or not T.any():w.writerow([seed,name,i,r,'terminal','','']);continue
                A,F,fix=frontier(T)
                seq=order(T)
                if seq is not None:assert all(A[b]==F[b]==fix(seq[:b]) for b in range(9))
                assert (A>=F).all()
                w.writerow([seed,name,i,r,'open',int(seq is not None),' '.join(map(str,A-F))])
        f.flush()
