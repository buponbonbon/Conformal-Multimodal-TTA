import sys
from contextlib import contextmanager, closing
from threading import Thread
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
import json
import sqlite3
from api import server
from history import restore, export
from E249 import panels,solve,encode
from frontier import digest


@contextmanager
def running(path,*,allow_legacy=False):
    with server(path,allow_legacy=allow_legacy) as http:
        t=Thread(target=http.serve_forever)
        t.start()
        def call(path='/history',data=None,expected=(200,201)):
            with closing(HTTPConnection(*http.server_address,timeout=30)) as conn:
                conn.request('GET' if data is None else 'POST',path,
                             None if data is None else encode(data),{'Content-Type':'application/json'})
                r=conn.getresponse()
                body=json.load(r)
                assert r.status in expected,(r.status,body)
                return body
        try:
            yield call
        finally:
            http.shutdown()
            t.join()


def check(k):
    with TemporaryDirectory() as tmp:
        path=tmp+'/db'
        archives=list(panels(k,8,6,4))
        requests=[dict(archive=a) for a in archives]+[dict(archive=a,proof=solve(a)) for a in archives]
        if k==261:
            with closing(sqlite3.connect(path)) as db,db:
                db.execute('CREATE TABLE audits(id TEXT PRIMARY KEY, body BLOB NOT NULL)')
                obj=requests[-1]
                db.execute('INSERT INTO audits VALUES (?,?)',(digest(obj),encode(obj)))
        with running(path,allow_legacy=k==261) as call:
            def send(data):
                return call('/audits',data)
            with ThreadPoolExecutor(4 if k==260 else 1) as pool:
                responses=list(pool.map(send,requests))
            call('/audits',{},(400,))
            data=call()
        with running(path) as call:
            assert call()==data
        assert len(data['events'])==16+(k==261) and len(data['objects'])==8
        assert len({r['head'] for r in responses})==16
        for req,r in zip(requests,responses):
            assert data['objects'][r['id']]['archive']==req['archive']
            assert any(key==r['id'] and head==r['head'] and kind==('import' if 'proof' in req else 'create')
                       for seq,key,kind,head in data['events'])
        if k==261:
            assert data['events'][0][2]=='legacy'
        restore(tmp+'/new',data,data['head'])
        with running(tmp+'/new') as call:
            assert encode(call())==encode(data)
            for key,obj in data['objects'].items():
                assert call('/audits/'+key)==obj
        print('PASS events',len(data['events']),'objects 8 restart and restore equal')


if __name__=='__main__':
    check(int(sys.argv[1]))
