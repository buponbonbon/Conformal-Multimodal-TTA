from sparse import *
from time import perf_counter
def trial(task):
    path,b=task
    data=np.load(path); S=data['S']; y=data['y']
    d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
    a=run(d,y,S.mean(0),b,'fast')
    start=perf_counter()
    l,h=ceiling(d,y,b);l=max(l,a)
    plain=attempt(d,y,b,l,h,True)
    mid=perf_counter()
    prop=attempt(d,y,b,l,h)
    L,H=max(plain[0],prop[0]),min(plain[1],prop[1])
    if L<H:L,H=refine(d,y,b,L,H)
    assert L<=H
    return [path.stem,b,a,l,h,*plain,*prop,L,H,round(mid-start,3),round(perf_counter()-mid,3)]
if __name__=='__main__':
    files=sorted(Path('/tmp').glob('held_*.npz'))
    assert len(files)==5
    with Pool(3) as pool,open('results/E227/test.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('task b fast initL initH plainL plainH propL propH L H baseSec extraSec'.split())
        for r in pool.imap(trial,[(p,b) for p in files for b in [128,153,179,204,230]]):w.writerow(r);f.flush()
