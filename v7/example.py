# RUN 376 Exact complementarity and price robustness. Check diminishing returns counterexample and forced ceiling by enumeration.
import json,sys
from pathlib import Path
from planner import options,solve
p=json.loads(Path('results/E368/example.json').read_text())
plans,fees,good=options(p)
v=good.sum(1)
for i in range(256):
    j=sum(1<<k for k,o in enumerate(p['known']) if o and i>>k&1)
    if v[i]+v[0]>v[j]+v[i^j]:
        print('mask, review, buy, empty',[(k,int(v[k])) for k in [i,j,i^j,0]])
        break
else:raise AssertionError
grid={}
for a,b in [(1,1),(2,1),(1,2)]:
    q=dict(p,cost=[c*(b if o else a) for c,o in zip(p['cost'],p['known'])])
    f=solve(q)
    assert f['joint'][-1][0]==v.max()==v[-1]
    grid[f'{a}-{b}']=f
    print(a,b,'first ceiling',next(x for x in f['joint'] if x[0]==v.max()),'budget 21',[x[21] for x in f.values()])
    print('changes',[(k,t) for k,t in enumerate(f['joint']) if not k or t!=f['joint'][k-1]])
Path('results/E'+sys.argv[1]+'/grid.json').write_text(json.dumps(grid))
print('PASS non-submodular objective and 3 price frontiers')
