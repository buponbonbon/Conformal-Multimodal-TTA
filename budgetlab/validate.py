from envelope import *
from multiprocessing import Pool
def pairrow(row):
    k,b,a,l,h=row
    b,l,h=map(int,(b,l,h))
    path=Path('/tmp/trajectories194/'+k+'.npz')
    if path.exists():
        data=np.load(path);S=data['S'][-1,:,:256];y=data['z'][:256]
    else:S=np.load('/tmp/nat_'+k+'.npy');y=np.load('/tmp/truth_'+k+'.npy')
    d=contrasts(S,[(i,i+1) for i in range(0,10,2)])
    if path.exists():
        a=run(d,y,S[:10].mean(0),b,'fast')
        l,h=ceiling(d,y,b)
        l=max(l,a)
    plain=attempt(d,y,b,l,h,True)
    prop=attempt(d,y,b,l,h)
    assert max(plain[0],prop[0])<=min(plain[1],prop[1])
    return [k,b,a,l,h,*plain,*prop]
if __name__=='__main__':
    test=[[p.stem,b,0,0,5] for p in sorted(Path('/tmp/trajectories194').glob('*.npz')) for b in [128,153,179,204,230]]
    with Pool(3) as pool,open('results/E223/test.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('source b fast initialL initialH plainL plainH propL propH'.split())
        for r in pool.imap(pairrow,test+list(csv.reader(open('results/E220/brackets.csv')))[1:]):w.writerow(r);f.flush()
