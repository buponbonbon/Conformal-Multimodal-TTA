from deadline import *
src=Path('neuro/policy.py').read_text()
old=list(csv.DictReader(open('results/E147/states.csv')))
with (out/'check.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['seed','data','b','adaptive','fixed','difference'])
 for seed in [14701,14702]:
    exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
    for name,scores,Z,y,orders in tables(False):
        rows=[r for r in old if int(r['seed'])==seed and r['data']==name and r['gaps'] and sum(map(int,r['gaps'].split()))]
        if not rows:continue
        assert len(rows)==1 and rows[0]['cap']=='0'
        B,A=scores[0],scores[int(rows[0]['rival'])]
        Z=Z[[int(f'{i:08b}'[::-1],2) for i in range(256)]]
        def win(x):return ((Z@(2*(x[:,None]>x)+(x[:,None]==x)))*(1-Z)).sum(1)
        p=Z.sum(1)
        T=50*(win(B)-win(A))>p*(100-p)
        for u in [1,4]:
            b=B>=.5;a=A>=.5;U=u*p+(5-u)*b.sum();W=u*p+(5-u)*a.sum()
            T&=500*((Z@b)*W-(Z@a)*U)>U*W
        for k,delta in enumerate(map(int,rows[0]['gaps'].split())):
            a,b=solve(T,0,[1]*8,k)[1:3]
            assert a-b==delta
            w.writerow([seed,name,k,a,b,delta])
