import sys
sys.path.insert(0,'v5')
from common import *
from collections import defaultdict
from engine import table,exclusions
def read(id):
    return {(r['name'],int(r['b'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(open('results/E'+id+'/curve.csv'))}
def survivors(m):
    data=defaultdict(list)
    if m==10:
        for name,items in json.loads(Path('results/E324/cuts.json').read_text()).items():
            for mask,b,v in items:data[name].append((mask,b))
        files=['321/proofs']
    else:files=['327/proofs','332/delta']
    for file in files:
        for line in open('results/E'+file+'.jsonl'):
            name,b,J,v=json.loads(line)
            if J!='rows':data[name].append((sum(1<<j for j in J),b))
    for line in open("results/E334/delta.jsonl"):
        name,b,J,v=json.loads(line)
        if J!="rows":data[name].append((sum(1<<j for j in J),b))
    sizes=np.array([i.bit_count() for i in range(1<<m)],np.int8)
    groups=[np.flatnonzero(sizes==k) for k in range(m+1)]
    for name,s,y,d,o in panels(m):
        starts=np.zeros(1<<m,np.int16)
        G,H=table(d,y)
        for mask,b in exclusions(G,H,10 if m==10 else 3)+data[name]:
            starts[mask]=max(starts[mask],b+1)
        for j in range(m):
            z=starts.reshape(-1,2,1<<j)
            np.maximum(z[:,0],z[:,1],out=z[:,1])
        yield name,y,d,G,H,starts,groups
