"""Independent audit of E270b. No v2 generator or v1 solver imports."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from hashlib import sha256

root=Path('results')
with (root/'E270b/curve.csv').open() as f:
    rows=list(csv.DictReader(f))
life=json.loads((root/'E270b/life.json').read_text())
checked=cuts=0
hashes={r.split()[0]:r.split()[-1] for r in (root/'E244/fit.txt').read_text().splitlines()}
assert len(hashes)==18 and len(rows)==2376
for key,expected in hashes.items():
    with np.load('/tmp/scores244/'+key+'.npz') as raw:
        S,Y=raw['S'],raw['y']
    assert sha256(S.tobytes()+Y.tobytes()).hexdigest()==expected
    for split in (0,1):
        name=f'{key}_{split}'
        obj=json.loads((root/f'E245/{name}_10.json').read_text())
        ix=slice(split*1024,split*1024+1024)
        y=Y[ix]
        ranks=(2*rankdata(S[:,ix],axis=1)).astype('int64')
        d=ranks[::2]-ranks[1::2]
        p=int(y.sum())
        score=50*(d@y)-p*(1024-p)
        sign=np.where(score>0,1,-1)
        g=np.maximum(0,(50*d+2*p-1024)*(2*y-1)*sign[:,None])
        allowance=abs(score)-(score>0)
        for j in np.flatnonzero(score>0):
            ok=[0]
            for t in (0,1):
                a=sorted(int(v) for v in g[j,y==t] if v>0)[:308]
                total=0
                for k,v in enumerate(a,1):
                    total+=v
                    if total<=int(allowance[j])+k*k:
                        ok.append(k)
            allowance[j]+=max(ok)**2
        groups=np.arange(1024)
        size=np.array([x.bit_count() for x in range(1024)])
        dead=np.full(1024,-1)
        for (members,weights),(mask,end) in zip(obj['proof'],life[name],strict=True):
            assert mask==sum(1<<i for i in members) and min(weights)>0
            cost=sum(int(allowance[i])*w for i,w in zip(members,weights,strict=True))
            prices=sorted(map(int,np.array(weights)@g[members]))
            assert 716<=end<1024 and sum(prices[:1024-end])>cost>=sum(prices[:1023-end])
            dead[groups&mask==mask]=np.maximum(dead[groups&mask==mask],end)
            cuts+=1
        assert max(size[dead<716])<=obj['hi']
        selected=set(obj['rows'])
        assert len(selected)==716
        by_gain=sorted(range(1024),key=lambda i:(i not in selected,-int(g[:,i].sum())))
        by_rank=sorted(range(1024),key=lambda i:-sum(abs(d[:,i])))
        def prefix(order,b):
            unknown=np.sort(d[:,order[b:]],axis=1)
            z=y[order[:b]]
            total=z.sum()+np.arange(1025-b)
            fixed=d[:,order[:b]]@z
            def margin(mat):
                return 50*(fixed[:,None]+np.c_[np.zeros(10,dtype=int),mat.cumsum(1)])-total*(1024-total)
            return int(sum((margin(unknown).min(1)>0)|(margin(unknown[:,::-1]).max(1)<=0)))
        assert prefix(by_gain,716)==obj['lo']
        # Reconstruct unweighted singleton and pair exclusion with sorted gain sums.
        gain=np.maximum(0,d*sign[:,None]*(2*y-1))
        need=abs(d).sum(1)//2+np.where(sign>0,1,-5242)
        dead_basic=np.full(1024,-1)
        for mask in groups[(size==1)|(size==2)]:
            jj=[i for i in range(10) if mask>>i&1]
            prefix_sum=np.r_[0,np.sort(gain[jj].sum(0))[::-1].cumsum()]
            expiry=int(np.argmax(prefix_sum>=sum(need[jj])))-1
            match=groups&mask==mask
            dead_basic[match]=np.maximum(dead_basic[match],expiry)
        panel=[r for r in rows if r['source']==key and int(r['split'])==split]
        assert [int(r['budget']) for r in panel]==sorted([*range(0,1025,16),716])
        for row in panel:
            b=int(row['budget'])
            l=max(prefix(by_rank,b),obj['lo'] if b>=716 else 0)
            h=min(max(size[dead_basic<b]),obj['hi'] if b<=716 else 10)
            lo=max(l,prefix(by_gain,b))
            hi=min(h,max(size[dead<b]))
            assert [l,h,lo,hi]==[int(row[k]) for k in ('base_lo','base_hi','lo','hi')]
            assert 0<=l<=lo<=hi<=h<=10
            checked+=1
print('Independent replay',checked,'cells',cuts,'weighted lifetimes')
