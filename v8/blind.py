# RUN 383 Locked blind benchmark, eight policies, three seeds, six uncertainty sets. Independent shift replay and noninterference.
import sys,csv,multiprocessing as mp
from nested import *
from independent import bounds
sys.path.insert(0,'v3')
from data import panels
budgets=[0,128,256,512,768,1024,1536]
arms='adaptive buy review first pooled random cheap static'.split()
def rank(arm,d,y,s,c,e,r,random,live):
    # y has -1 in every unrevealed position
    obs=s>0
    assert np.all(y[~obs]==-1)
    D=d[live];gain=abs(D).sum(0)/c
    if arm=='cheap':return -c
    if arm=='random':return random
    if arm=='pooled' or not len(D):return gain
    pos=y==1;p=pos.sum()
    sign=np.where(50*(D@pos)>p*(len(y)-p),1,-1)
    loss=D*(2*pos.astype(int)-1)*sign[:,None]
    loss[:,s!=1]=0
    level=np.partition(loss,-e-1,axis=1)[:,-e-1]
    h=np.maximum(0,loss-level[:,None])
    if r:h[np.arange(len(D)),loss.argmax(1)]=0
    check=h.sum(0)/c
    if arm=='first':return np.where(obs,check,gain+check.max()+1)
    return np.where(obs,check,gain)
def path(arm,d,y,o,c,e,r,random):
    s=o.copy();order=[]
    allowed=np.where(o==1,arm!='buy',arm!='review')
    while allowed.any():
        # At decision time only the current prefix is visible.
        mask=s>0
        def decide(x):
            masked=np.where(mask,x,-1)
            live=np.ones(len(d),bool)
            if arm in ('adaptive','buy','review','first','pooled','static'):
                l,h=scan(d,np.maximum(masked,0),s,e,r)
                live=(l<=0)&(h>0)
            return rank(arm,d,masked,s,c,e,r,random,live)
        w=decide(y)
        if not order:
            assert np.array_equal(w,decide(np.where(mask,y,1-y)))
        ids=np.argsort(-w,kind='stable')
        ids=ids[allowed[ids]]
        if arm not in ('random','cheap','static'):ids=ids[:16]
        order.extend(ids);allowed[ids]=False;s[ids]+=1
        if c[order].sum()>budgets[-1]:break
    return np.asarray(order)
def worker(task,initial=716):
    name,d,y,seed=task
    gen=np.random.default_rng(seed)
    o=np.zeros(len(y),int);o[gen.permutation(len(y))[:initial]]=1
    c=np.where(o,gen.integers(1,4,len(y)),gen.integers(2,6,len(y)))
    random=gen.random(len(y));rows=[]
    for e in [1,5,10]:
        for r in [0,1]:
            cache={}
            for arm in arms:
                idx=path(arm,d,y,o,c,e,r,random)
                assert len(set(idx))==len(idx)
                prev=-1
                for b in budgets:
                    ids=idx[c[idx].cumsum()<=b]
                    s=o.copy();s[ids]+=1
                    key=s.tobytes()
                    if key not in cache:
                        a=scan(d,y,s,e,r)
                        assert np.array_equal(a,bounds(d,y,s,e,r))
                        cache[key]=int(((a[0]>0)|(a[1]<=0)).sum())
                    v=cache[key];fee=c[ids].sum()
                    assert fee<=b and v>=prev
                    prev=v
                    rows.append([name,seed,e,r,b,arm,v,fee,len(ids),o[ids].sum()])
    return rows
if __name__=='__main__':
    scan=compile_scan()
    tasks=[(name,d,y,seed) for name,_,y,d,_ in panels(10) for seed in [383,384,385]]
    assert len(tasks)==108
    with mp.get_context('fork').Pool(2) as pool,open('results/E'+sys.argv[1]+'/blind.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('panel seed e r budget arm value fee actions reviews'.split())
        n=0
        for i,rows in enumerate(pool.imap(worker,tasks)):
            w.writerows(rows);n+=len(rows);f.flush()
            if i%6==5:print('completed',i+1)
    assert n==36288
    print('PASS',n,'blind cells, feasibility and independent extrema')
