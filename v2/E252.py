import sys, json, csv
from pathlib import Path
sys.path.insert(0,'budgetlab')
from portfolio import contrasts, verdict, np
from bounds import bracket

out = Path('results/E252')
s = Path('budgetlab/audit.html').read_text().split("demo').onclick=()=>show(")[1]
a = json.JSONDecoder().raw_decode(s)[0]
y = np.array(a['y'],dtype=np.int64)
d = contrasts(np.array(a['scores']),[(i,i+1) for i in range(0,20,2)])
rows = a['packet']['rows']
order = rows+sorted(set(range(len(y)))-set(rows))
cuts,first,curve = bracket(d,y,order)
sign = verdict(d,y)
g = np.maximum(0,d*sign[:,None]*(2*y-1))
h = abs(d).sum(1)//2+np.where(sign>0,1,-5242)
groups = [(i,) for i in range(10)]+[(i,j) for i in range(10) for j in range(i)]
gains = np.array([g[list(j)].sum(0) for j in groups])
demand = np.array([h[list(j)].sum() for j in groups])
masks = np.array([sum(1<<i for i in j) for j in groups])
contains = (np.arange(1024)[:,None]&masks)==masks
sizes = np.array([i.bit_count() for i in range(1024)])
improved = exact = 0
with (out/'curve.csv').open('w') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['budget','lower','upper','single_upper'])
    for b,(lo,hi) in enumerate(curve):
        z = np.full(1024,-1)
        z[order[:b]] = y[order[:b]]
        assert np.array_equal(verdict(d,z)!=0,np.array(first)<=b)
        blocked = np.partition(gains,1024-b,axis=1)[:,1024-b:].sum(1)<demand if b else demand>0
        assert set(masks[blocked])=={x['mask'] for x in cuts if b<=x['last']}
        assert hi==sizes[~contains[:,blocked].any(1)].max() and lo<=hi
        single = int(sum(~blocked[:10]))
        improved += single>hi
        exact += lo==hi
        w.writerow([b,lo,hi,single])
assert curve[716]==(10,10)
(out/'summary.json').write_text(json.dumps(dict(exact=exact,improved=improved,first=first,cuts=cuts)))
print(exact,improved)
