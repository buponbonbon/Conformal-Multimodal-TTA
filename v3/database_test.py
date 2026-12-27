# RUN 296 SQLite WAL throughput and encrypted roundtrip, 10000 accepted events, 4 clients and restart.
# RUN 297 Snapshot restore, crash with uncommitted write, rollback checkpoint and wrong key.
# RUN 298 Missing tables, ciphertext change, altered actor, history truncation. Fail closed, plus independent project separation.
from storage import *
from engine import solve
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import numpy as np,sys,subprocess
a=dict(labels=[1,0],pairs=[[[2,1],[1,2]]])
obj=dict(dataset='test',model='v1',archive=a,proof=solve(a,1))
secret=os.urandom(32)
k=int(sys.argv[1])
with TemporaryDirectory() as tmp:
    path=Path(tmp)/'db'
    st=Store(path,secret)
    if k==296:
        def send(i):
            t=time.perf_counter()
            r=st.write('lab','client'+str(i%4),obj,'import')
            return r['event'][0],time.perf_counter()-t
        start=time.perf_counter()
        with ThreadPoolExecutor(4) as pool:
            data=list(pool.map(send,range(10000)))
        elapsed=time.perf_counter()-start
        assert sorted(x[0] for x in data)==list(range(1,10001))
        s2=Store(path,secret,st.head)
        assert s2.read('lab',digest(obj))==obj
        assert len(s2.events('lab',9900,100))==100
        with closing(s2.db()) as db:
            assert db.execute('SELECT COUNT(*) FROM packages').fetchone()==(1,)
            assert b'labels' not in db.execute('SELECT body FROM packages').fetchone()[0]
        print('PASS 10000 events 1 unique 4 clients %.2fs p50 %.3f p95 %.3f ms'%(elapsed,*np.percentile([1000*t for _,t in data],[50,95])))
    if k==297:
        for i in range(20):st.write('lab','owner',dict(obj,model=str(i)))
        pin=st.backup(path.with_suffix('.copy'))
        code="""import sqlite3,os,sys
db=sqlite3.connect(sys.argv[1])
db.execute('BEGIN IMMEDIATE')
db.execute('DELETE FROM events')
os._exit(23)"""
        assert subprocess.run([sys.executable,'-c',code,str(path)]).returncode==23
        copy=Store(path.with_suffix('.copy'),secret,pin)
        assert copy.events('lab',0,100)==Store(path,secret,pin).events('lab',0,100)
        for key,head in [(secret,ROOT),(os.urandom(32),pin)]:
            try:Store(path,key,head)
            except ValueError:pass
            else:raise AssertionError
        print('PASS 20 committed events after crash and restore, wrong checkpoint and key rejected')
    if k==298:
        st.write('lab','owner',obj)
        st.write('extra','guest',obj)
        assert len(st.events('lab',0,100))==1
        for j,sql in enumerate(['DROP TABLE events','DROP TABLE packages','DROP TABLE identity',
                                'UPDATE packages SET body=zeroblob(length(body))',
                                "UPDATE events SET actor='changed'",'DELETE FROM events WHERE seq=2']):
            backup=Path(tmp)/str(j)
            pin=st.backup(backup)
            with closing(sqlite3.connect(backup)) as db,db:db.execute(sql)
            try:Store(backup,secret,pin)
            except (ValueError,InvalidTag,InvalidSignature,sqlite3.DatabaseError):pass
            else:raise AssertionError
        print('PASS 6 corrupt snapshots rejected and project filter verified')
