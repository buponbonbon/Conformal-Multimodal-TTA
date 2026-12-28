# RUN 325 Local large-packet drill. Four clients, 100 distinct synthetic 1024-row ten-pair archives, restore pinned backup and compare every event and package. No production claim.
from base import *
from engine import solve
from storage import Store,digest
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from time import perf_counter
import os
def packet(i):
    rng=np.random.default_rng(325000+i)
    a=dict(labels=rng.integers(2,size=1024).tolist(),pairs=rng.integers(2049,size=(10,2,1024)).tolist())
    return dict(dataset='synthetic',model='fixture',archive=a,proof=solve(a,1))
with TemporaryDirectory() as tmp:
    key=os.urandom(32)
    db=Store(Path(tmp)/'live',key)
    data=[packet(i) for i in range(100)]
    def write(i):
        t=perf_counter()
        receipt=db.write('lab','actor'+str(i%4),data[i])
        return receipt['event'][0],receipt['id'],perf_counter()-t
    start=perf_counter()
    with ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(write,range(100)))
    elapsed=perf_counter()-start
    assert sorted(seq for seq,_,_ in rows)==list(range(1,101))
    assert len({k for _,k,_ in rows})==100
    snap=Path(tmp)/'snapshot'
    start=perf_counter()
    pin=db.backup(snap)
    saved=perf_counter()-start
    start=perf_counter()
    restored=Store(snap,key,pin)
    latency=perf_counter()-start
    events=restored.events('lab',0,100)
    assert events==db.events('lab',0,100)
    for (seq,k,_),obj in zip(rows,data):
        assert events[seq-1]['id']==digest(obj)==k and restored.read('lab',k)==obj
    print('bytes, write s, write p95 ms, backup s, restore s',snap.stat().st_size,elapsed,np.percentile([r[2]*1000 for r in rows],95),saved,latency)
    print('PASS 100 distinct synthetic archives, 100 events, full pinned restore')
