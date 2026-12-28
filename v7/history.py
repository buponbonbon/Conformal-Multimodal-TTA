# RUN 380 Live history integrity. Reject every altered event, deleted tail and altered payload before read, append or list. Replay 105 events across pages and restore.
import tempfile,json,sqlite3
from pathlib import Path
from store7 import Store,InvalidSignature,InvalidTag
from planner import solve
from contextlib import closing
p=json.loads(Path('results/E368/example.json').read_text())
obj=dict(input=p,frontier=solve(p))
with tempfile.TemporaryDirectory() as d:
    db=Store(d+'/a',bytes(32))
    for i in range(105):
        r=db.write('local','owner',obj)
        assert r['event'][0]==i+1
    rows=db.events('local',0,100)+db.events('local',100,100)
    assert [r['seq'] for r in rows]==list(range(1,106))
    key=r['id']
    bad=0
    for i,sql in enumerate(["UPDATE events SET actor='changed' WHERE seq=2","DELETE FROM events WHERE seq=105","UPDATE events SET signature=zeroblob(64) WHERE seq=6","UPDATE packages SET body=zeroblob(length(body))"]):
        target=d+'/'+str(i)
        pin=db.backup(target)
        copy=Store(target,bytes(32),pin)
        assert copy.read('local',key)==obj and copy.events('local',100,100)==rows[100:]
        with closing(sqlite3.connect(target)) as conn,conn:conn.execute(sql)
        for f in [lambda:copy.read('local',key),lambda:copy.events('local',0,100),lambda:copy.write('local','owner',obj),lambda:Store(target,bytes(32),pin)]:
            try:f()
            except (ValueError,InvalidSignature,InvalidTag):bad+=1
            else:raise AssertionError(sql)
    assert bad==16
import testapp  # run Chromium regression in the same acceptance matrix
print('PASS 105 events, two pages, four restores and 16 refusals across history, read, write and reopen')
