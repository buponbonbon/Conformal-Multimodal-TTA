from api import server, sqlite3, json, digest, encode, closing
from E249 import panels, Path, solve
from http.client import HTTPConnection
from tempfile import TemporaryDirectory
from threading import Thread
from contextlib import contextmanager


@contextmanager
def running(path):
    with server(path) as http:
        t = Thread(target=http.serve_forever)
        t.start()
        try:
            yield http.server_address
        finally:
            http.shutdown()
            t.join()


def call(status, suffix='', data=None):
    with closing(HTTPConnection(*address,timeout=30)) as conn:
        conn.request('GET' if data is None else 'POST','/audits'+suffix,
                     None if data is None else encode(data),{'Content-Type':'application/json'})
        r = conn.getresponse()
        body = json.load(r)
        assert r.status==status,(status,r.status,body)
        return body


with TemporaryDirectory() as tmp:
    path = tmp+'/test.db'
    records = {}
    with running(path) as address:
        for a in [*panels(251,12,7,4),*panels(251,1,12,8)]:
            obj = dict(archive=a,proof=solve(a))
            key = digest(obj)
            assert call(201,data=dict(archive=a))==call(200,data=obj)==dict(id=key)
            records[key]=obj
        for bad in [None,{},dict(labels=[True],pairs=[]),dict(a,labels=[2]*12)]:
            call(400,data=dict(archive=bad))
        call(400,data=dict(archive=a,proof={}))
        call(404,'/'+'0'*64)
    with running(path) as address:
        for key,obj in records.items():
            assert call(200,'/'+key)==obj
            assert call(200,'/'+key+'/conflicts')==obj['proof']['conflicts']
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('SELECT COUNT(*) FROM audits').fetchone()==(13,)
            obj['proof']['minimum'][0]=1
            assert digest(obj)!=key
            with db:
                db.execute('UPDATE audits SET body=? WHERE id=?',(encode(obj),key))
                db.execute('INSERT INTO audits VALUES (?,?)',(digest(obj),encode(obj)))
            for k in (key,digest(obj)):
                call(500,'/'+k)
                call(500,'/'+k+'/conflicts')
Path('results/E251/summary.json').write_bytes(encode(dict(created=13,repeated=13,
    restored=13,explanations=13,invalid=5,missing=1,corrupt_reads_blocked=4)))
