from policy import *
def solve(T,j,cost,budget):
    good=sum(1<<int(l) for l in np.where(T)[0])
    if good in [0,(1<<M)-1]:return [0]*9
    fees=[sum(c for i,c in enumerate(cost) if mask>>i&1) for mask in range(M)]
    fixed=[0]*M
    cert=[]
    # Score fixed disclosure masks by their cells intersecting the success region.
    for mask in range(M):
        if fees[mask]<=budget:
            fixed[mask]=M-len({int(l)&mask for l in np.where(T)[0]})*(1<<(N-mask.bit_count()))
        if not T[j] and all((int(l)^j)&mask for l in np.where(T)[0]):cert.append(mask)
    f=max(range(M),key=lambda m:(fixed[m],-fees[m],-m))
    root=(1<<M)-1
    @lru_cache(None)
    def dp(S,mask):
        if not S&good:return S,-1
        if S&good==S:return 0,-1
        win=0;idx=-1
        for i,c in enumerate(cost):
            if mask>>i&1 or fees[mask]+c>budget:continue
            m=mask|1<<i
            t=dp(S&sub[i],m)[0]|dp(S&~sub[i],m)[0]
            if t.bit_count()>win.bit_count():win=t;idx=i
        return win,idx
    win=dp(root,0)[0]
    assert win.bit_count()>=fixed[f] and not win&good
    def stop(l,m):return int(not any((int(a)^l)&m==0 for a in np.where(T)[0]))
    cheap=unit=0
    for ids in [sorted(range(N),key=lambda i:cost[i]),range(N)]:
        m=0
        for i in ids:
            if fees[m]+cost[i]<=budget:m|=1<<i
        if isinstance(ids,range):unit=stop(j,m)
        else:cheap=stop(j,m)
    for l in range(M):
        S=root;m=0
        while True:
            i=dp(S,m)[1]
            if i<0:break
            m|=1<<i;S&=sub[i] if l>>i&1 else ~sub[i]
        assert fees[m]<=budget and int(not S&good)==(win>>l&1)
    return [1,win.bit_count(),fixed[f],win>>j&1,stop(j,f),cheap,unit,min((fees[m] for m in cert),default=0),min(((m.bit_count(),fees[m]) for m in cert),default=(0,0))[1]]
if __name__=='__main__':
    src=Path('neuro/policy.py').read_text()
    with (out/'cells.csv').open('w') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow('seed data rival r type open branches fixedbranches replay fixed cheap rankorder hindsight minsize'.split())
        for seed in range(13701,13704):
            exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
            for name,scores,Z,y,orders in tables(False):
                j=sum(int(x)<<i for i,x in enumerate(y))
                hidden=[int(np.where(Z[0]!=Z[1<<i])[0][0]) for i in range(N)]
                fees=np.random.default_rng(seed).choice([1,2,4],size=100)[hidden].tolist()
                for i in [1,2]:
                    if min(scores[0].max(),scores[i].max())<.5:
                        with (out/"excluded.txt").open("a") as f:print(name,seed,i,"no predicted positives",file=f)
                        continue
                    for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                        for tag,c,b in [('C',[1]*N,3),('E',fees,6),('stress',[4,4,2,2,1,1,1,1],6)]:
                            w.writerow([seed,name,i,r,tag]+solve(T,j,c,b))
                file.flush()
