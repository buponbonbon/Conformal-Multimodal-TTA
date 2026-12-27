from grid import *
from hashlib import sha256
import csv


def load():
    for row in Path('results/E244/fit.txt').read_text().splitlines():
        key,*_,expected=row.split()
        with np.load('/tmp/scores244/'+key+'.npz') as data:
            s,y=data['S'],data['y']
        assert sha256(s.tobytes()+y.tobytes()).hexdigest()==expected
        for split in (0,1):
            ix=slice(split*1024,(split+1)*1024)
            d=contrasts(s[:,ix],[(j,j+1) for j in range(0,20,2)])
            yield key,split,d,y[ix]


def measure():
    records=[]
    grid=sorted([*range(0,1025,16),716])
    with Path('results/E269/curve.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['source','split','budget','lo','hi'])
        for key,split,d,y in load():
            order=np.argsort(-abs(d).sum(0),kind='stable').tolist()
            times,out=compare(d,y,order,grid,4)
            records.append([key,split,times])
            w.writerows([key,split,b,*cell] for b,cell in zip(grid,out))
    assert len(records)==36
    Path('results/E269/time.json').write_text(json.dumps(records))
    a,b=np.median([t for _,_,t in records],axis=2).sum(0)
    gain=100*(1-b/a)
    print('2376 matched independent %.3fs shared %.3fs reduction %.2f%%'%(a,b,gain),'PASS' if gain>=30 else 'FAIL')


def evaluate():
    records=json.loads(Path('results/E269/time.json').read_text())
    times=np.median([t for _,_,t in records],axis=2).reshape(18,2,2).sum(1)
    draws=np.random.default_rng(270).integers(18,size=(10000,18))
    a,b=times[draws].sum(1).T
    ci=np.percentile(100*(1-b/a),[2.5,97.5])
    with open('results/E245/run.csv') as f:
        ref={(r['source'],int(r['split'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)
             if r['m']=='10' and r['method']=='recovery'}
    with open('results/E269/curve.csv') as f:
        table={(r['source'],int(r['split']),int(r['budget'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
    assert len(table)==2376 and len(ref)==36
    stats=[]
    for key,split,d,y in load():
        order=np.argsort(-abs(d).sum(0),kind='stable').tolist()
        cuts,first,curve=bracket(d,y,order)
        assert all(curve[b]==table[key,split,b] for b in [*range(0,1025,16),716])
        lo,hi=curve[716]
        l,h=ref[key,split]
        assert max(lo,l)<=min(hi,h)
        stats.append([key,split,l,h,lo,hi,max(lo,l),min(hi,h)])
    out=Path('results/E270')
    with (out/'comparison.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source split v1_lo v1_hi prefix_lo pair_hi joint_lo joint_hi'.split())
        w.writerows(stats)
    exact=[sum(r[i]==r[i+1] for r in stats) for i in (2,4,6)]
    widths=[sum(r[i+1]-r[i] for r in stats) for i in (2,4,6)]
    print('total widths',widths,'exact',exact)
    print('PASS 18 sources bootstrap CI %.2f to %.2f percent. exact %d of 2376. b716 v1 %d grid %d intersection %d of 36'%(*ci,sum(l==h for l,h in table.values()),*exact))


if __name__=='__main__':
    {'269':measure,'270':evaluate}[sys.argv[1]]()
