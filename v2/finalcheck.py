from test_history import *
from playwright.sync_api import sync_playwright
from history import initialize

for k in (259,260,261):
    check(k)
with TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    with server(tmp+'/web') as http:
        Thread(target=http.serve_forever,daemon=True).start()
        page.goto('http://127.0.0.1:'+str(http.server_port))
        for a in panels(271,12,7,5):
            obj=dict(archive=a,proof=solve(a))
            assert page.evaluate('async ([o,id])=>await replay(o,id)',[obj,digest(obj)])==obj['proof']
            bad=dict(obj,extra='unexpected')
            for key in (digest(obj),digest(bad)):
                assert page.evaluate('async ([o,id])=>{try{await replay(o,id);return false}catch{return true}}',[bad,key])
        page.click('#demo')
        page.wait_for_selector('#view',timeout=5000)
        http.shutdown()
    browser.close()
    for table in ('events','audits'):
        path=tmp+'/'+table
        with running(path) as call:
            call('/audits',obj)
            call('/audits',obj)
        with closing(sqlite3.connect(path)) as db,db:
            db.execute('DROP TABLE '+table)
        for legacy in (True,False):
            try:
                with server(path,allow_legacy=legacy):
                    raise AssertionError('damaged database opened')
            except ValueError:
                pass
        with closing(sqlite3.connect(path)) as db:
            assert not db.execute('SELECT name FROM sqlite_master WHERE name=?',(table,)).fetchone()
    with closing(sqlite3.connect(tmp+'/old')) as db,db:
        db.execute('CREATE TABLE audits(id TEXT PRIMARY KEY, body BLOB NOT NULL)')
        try:
            initialize(db)
        except ValueError:
            pass
        else:
            raise AssertionError
print('PASS 12 valid, 24 extra fields rejected, 4 missing table cases blocked, explicit migration and 3 history regressions')
