# RUN 358 Streaming removal counts after sorting, compare exact extrema and elapsed time against net reference. Report medians by radius. Recheck 184320 small witnesses and search overlap.
from live import *
from hull import extreme
from net import bounds
from tiny import cases,direct
from scipy.stats import rankdata
from time import perf_counter
from screen6 import work
from concurrent.futures import ThreadPoolExecutor
out=Path('results/E'+sys.argv[1])
pool=ThreadPoolExecutor(2)
jobs=[pool.submit(work,j) for j in [('distance','https://www.theoryofcomputing.org/articles/v008a019/v008a019.pdf'),('dist2','https://cs.brown.edu/people/pfelzens/papers/dt-final.pdf')]]
z=np.arange(128)[:,None]>>np.arange(7)&1
count=0
for s,y,c in cases():
    score=direct(s,z)
    ranks=(2*rankdata(s,axis=2)).astype(int)
    d=ranks[:,0]-ranks[:,1]
    for S in z.astype(bool):
        dist=(z!=y)@S.astype(int)
        for e in range(int(S.sum())+1):
            sub=score[dist<=e]
            for sign,ref in [(1,sub.min(0)),(-1,sub.max(0))]:
                for j,row in enumerate(d):
                    v,w=extreme(row,y,S,e,sign)
                    assert v==ref[j]==score[int(np.dot(w,1<<np.arange(7))),j]
                    assert np.count_nonzero(S&(y!=w))<=e
                    count+=1
print('small',count)
(out/'prior.json').write_text(json.dumps([j.result() for j in jobs],indent=2))
times=defaultdict(list)
with open(out/'timing.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['name','e','net_s','stream_s'])
    for i,(name,s,y,d,o) in enumerate(panels(10)):
        S=np.arange(1024)<716
        for e in [0,1,10,100,716]:
            vals=[None,None];elapsed=[0.,0.]
            for mode in [i%2,1-i%2]:
                t=perf_counter()
                if mode:vals[mode]=np.array([[extreme(row,y,S,e,sign)[0] for row in d] for sign in [1,-1]])
                else:vals[mode]=np.array(bounds(d,y,S,e))
                elapsed[mode]=perf_counter()-t
            assert np.array_equal(*vals)
            times[e].append(elapsed)
            w.writerow([name,e,*elapsed])
for e,vals in times.items():print(e,'median ms',*(np.median(vals,axis=0)*1000).round(3))
print('PASS scan equivalence',count,3600)
