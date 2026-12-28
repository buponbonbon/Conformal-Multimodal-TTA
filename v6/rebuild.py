# RUN 346 Validate E342 and E344 from E334, replay every claim including deterministic batches. Record surviving groups.
from batch import *
def replay_all(out):
    old=read('334')
    stages=[('342',read('342')),('344',read('344'))]
    records=defaultdict(list)
    for src,_ in stages:
        for line in open('results/E'+src+'/proof.jsonl'):
            name,*rest=json.loads(line)
            records[src,name].append(rest)
    stats=defaultdict(int)
    with open(out/'live.jsonl','w') as f:
        for m in [10,20]:
            for name,y,d,G,H,starts,groups in survivors(m):
                lo,hi=np.array([old[name,b] for b in GRID]).T
                for src,curve in stages:
                    for b,J,how,obj in records.pop((src,name),[]):
                        assert b in GRID
                        if how=='batch':
                            pool=groups[J]
                            live=pool[starts[pool]<=b]
                            assert len(live)==obj
                            for ids,v in separate(live,G,H[:,1024-b],b):
                                assert min(v)>0 and max(v)<=10**6
                                key=sum(1<<j for j in ids)
                                starts[key]=max(starts[key],b+1)
                                stats['batch cuts']+=1
                            continue
                        assert J==sorted(set(J)) and min(J)>=0 and max(J)<m
                        validate(d[J],y,b,how,obj)
                        stats[how]+=1
                        if how=='cut':
                            key=sum(1<<j for j in J)
                            starts[key]=max(starts[key],b+1)
                        else:lo[GRID.index(b):]=np.maximum(lo[GRID.index(b):],len(J))
                    for j in range(m):
                        z=starts.reshape(-1,2,1<<j)
                        np.maximum(z[:,0],z[:,1],out=z[:,1])
                    for i,b in enumerate(GRID):
                        l,h=curve.pop((name,b))
                        assert lo[i]>=l and h<=hi[i] and l<=h
                        if h<hi[i]:
                            assert not np.any(starts[groups[h+1]]<=b),(name,b,h)
                        hi[i]=h
                        if l<h and src=='344':
                            for k in range(l+1,h+1):
                                masks=groups[k]
                                live=masks[starts[masks]<=b]
                                print(json.dumps([name,b,k,live.tolist()]),file=f)
                    assert min(np.diff(hi))>=0 and min(np.diff(lo))>=0
    assert not records and all(not table for _,table in stages)
    print('PASS replay',dict(stats))
replay_all(Path('results/E'+sys.argv[1]))
