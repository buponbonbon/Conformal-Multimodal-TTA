"""Extend verified v1 certificates to nearby budgets without changing v1."""
from benchmark import *
from checkproof import check
from envelope import sandwich


def extend(d,y,obj):
    # At larger budgets r shrinks, so H(716) stays a valid (loose) allowance.
    # At smaller budgets every feasible set can be padded to 716 rows.
    g,h,_=sandwich(d,y,716)
    life=[]
    for group,weights in obj['proof']:
        w=np.array(weights,dtype=np.int64)
        need=int(w@(g[group].sum(1)-h[group]))
        gain=w@g[group]
        end=int(np.searchsorted(np.sort(gain)[::-1].cumsum(),need))
        assert 716<=end<1024
        for b in (end,end+1):
            remainder=sum(map(int,np.partition(gain,1024-b)[:1024-b]))
            assert (remainder>int(w@h[group]))==(b==end)
        life.append((sum(1<<i for i in group),end))
    # first budget at which a group survives every inherited conflict
    starts=np.zeros(1024,dtype=int)
    for mask,last in life:
        starts[mask]=max(starts[mask],last+1)
    for j in range(10):
        a=starts.reshape(-1,2,1<<j)
        a[:,1]=np.maximum(a[:,1],a[:,0])
    size=np.array([i.bit_count() for i in range(1024)])
    upper=[int(size[starts<=b].max()) for b in range(1025)]
    selected=set(obj['rows'])
    order=sorted(range(1024),key=lambda i:(i not in selected,-int(g[:,i].sum())))
    _,_,curve=bracket(d,y,order)
    return curve,upper,life


if __name__=='__main__':
    out=Path('results/E270b')
    widths=np.zeros(3,dtype=int)
    closed=np.zeros(3,dtype=int)
    lifetimes={}
    with (out/'curve.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('source split budget base_lo base_hi lo hi'.split())
        for key,split,d,y in load():
            obj=json.loads(Path(f'results/E245/{key}_{split}_10.json').read_text())
            with np.load('/tmp/scores244/'+key+'.npz') as data:
                check(data['S'][:,1024*split:1024*(split+1)],y,10,'recovery',obj)
            order=np.argsort(-abs(d).sum(0),kind='stable').tolist()
            _,_,original=bracket(d,y,order)
            extra,upper,life=extend(d,y,obj)
            lifetimes[f'{key}_{split}']=life
            prev=(0,0)
            for b in sorted([*range(0,1025,16),716]):
                l,h=original[b]
                if b>=716:
                    l=max(l,obj['lo'])
                if b<=716:
                    h=min(h,obj['hi'])
                low=max(l,extra[b][0])
                high=min(h,upper[b])
                assert prev[0]<=low<=high and prev[1]<=high
                prev=low,high
                z=np.full(1024,-1)
                # Verify the two lower bounds directly via the single-budget scanner.
                gain=sandwich(d,y,716)[0]
                rows=set(obj['rows'])
                alt=sorted(range(1024),key=lambda i:(i not in rows,-int(gain[:,i].sum())))
                z[alt[:b]]=y[alt[:b]]
                assert int(np.count_nonzero(verdict(d,z)))==extra[b][0]
                gaps=np.array([h-l,h-low,high-low])
                widths+=gaps
                closed+=gaps==0
                w.writerow([key,split,b,l,h,low,high])
    (out/'life.json').write_text(json.dumps(lifetimes))
    print('cuts',sum(map(len,lifetimes.values())))
    print('widths',*widths,'closed',*closed,'PASS' if widths[0]>widths[1]>widths[2] else 'HOLD')
