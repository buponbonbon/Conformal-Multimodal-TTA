# RUN 360 Exact compiled envelope vs direct completion oracle and E356 net reference. Median of three timings per panel, include wrapper and witness construction.
from live import *
from native import compile_oracle
from net import bounds
from tiny import cases,direct
from scipy.stats import rankdata
from time import perf_counter
scan=compile_oracle()
def validate(d,y,S,e,v,w):
    assert np.all((S&(w!=y)).sum(2)<=e)
    p=w.sum(2)
    assert np.array_equal(50*(w*d).sum(2)-p*(len(y)-p),v)
z=np.arange(128)[:,None]>>np.arange(7)&1
count=0
for s,y,c in cases():
    values=direct(s,z)
    ranks=(2*rankdata(s,axis=2)).astype(int)
    d=ranks[:,0]-ranks[:,1]
    for S in z.astype(bool):
        dist=(z!=y)@S.astype(int)
        for e in range(int(S.sum())+1):
            sub=values[dist<=e]
            v,w=scan(d,y,S,e)
            validate(d,y,S,e,v,w)
            assert np.array_equal(v,[sub.min(0),sub.max(0)])
            assert np.array_equal(values[w@(1<<np.arange(7)),np.arange(4)],v)
            count+=8
print('small',count)
times=defaultdict(list)
with open('results/E'+sys.argv[1]+'/timing.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['name','e','net_ms','native_ms'])
    for i,(name,s,y,d,o) in enumerate(panels(10)):
        S=np.arange(1024)<716
        for e in [0,1,10,100,716]:
            elapsed=np.zeros((3,2))
            for rep in range(3):
                for mode in [(i+rep)%2,1-(i+rep)%2]:
                    t=perf_counter()
                    if mode:v,w=scan(d,y,S,e)
                    else:ref=bounds(d,y,S,e)
                    elapsed[rep,mode]=1000*(perf_counter()-t)
                assert np.array_equal(v,ref)
                validate(d,y,S,e,v,w)
            med=np.median(elapsed,axis=0)
            writer.writerow([name,e,*med]);times[e].append(med)
for e,a in times.items():
    print(e,'ms',*np.median(a,axis=0).round(4),'native wins',sum(x[1]<x[0] for x in a))
print('PASS native extrema',count,3600)
