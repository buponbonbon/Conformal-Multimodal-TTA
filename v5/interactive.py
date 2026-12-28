# RUN 337 Real Chromium and loopback HTTP, verify, store, restart, read and reject tampering and wrong access.
import api,os,secrets,threading,socket,time,uvicorn,json,tempfile,urllib.request,urllib.error
from mutations import real
from playwright.sync_api import sync_playwright,expect
from contextlib import contextmanager
@contextmanager
def launch(db):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        url='http://127.0.0.1:'+str(sock.getsockname()[1])
        server=uvicorn.Server(uvicorn.Config(api.create(db,token),log_level='error'))
        t=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True)
        t.start()
        try:
            for _ in range(200):
                if server.started:break
                time.sleep(.02)
            assert server.started
            yield url
        finally:
            server.should_exit=True
            t.join(5)
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
    token=secrets.token_hex(32)
    key=os.urandom(32)
    path=tmp+'/vault'
    db=api.Store(path,key)
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    p=next(real())
    bad=json.dumps(dict(p,proof=[[],[]]))
    with launch(db) as url:
        page.goto(url)
        page.fill('#token',token)
        page.fill('#packet',json.dumps(p))
        page.click('#local')
        expect(page.locator('#summary')).to_contain_text('đơn vị nguyên')
        page.locator('#budget').press('End')
        expect(page.locator('#result')).to_contain_text('chưa kết luận')
        page.locator('#budget').press('Home')
        expect(page.locator('#result')).to_contain_text('Không thể')
        page.click('#save')
        expect(page.locator('#status')).to_contain_text('Đã lưu')
        ident=page.input_value('#key')
        for body,auth,code in [(bad,token,422),(bad,'wrong',401),('{"x":1,"x":2}',token,422)]:
            try:urllib.request.urlopen(urllib.request.Request(url+'/api/v5/exclusions',body.encode(),headers={'Authorization':'Bearer '+auth}))
            except urllib.error.HTTPError as e:assert e.code==code
            else:raise AssertionError
        assert len(db.events('local',0,100))==1
    with launch(api.Store(path,key,db.head)) as url:
        page.goto(url)
        page.fill('#token',token)
        page.click('#events')
        page.locator('#list button').first.click()
        expect(page.locator('#status')).to_contain_text('Đã kiểm lại')
        assert json.loads(page.input_value('#packet'))==p
        page.fill('#packet',bad)
        page.click('#save')
        expect(page.locator('#status')).to_contain_text('Không xác nhận')
    browser.close()
print('PASS local explanation, budget endpoints, history, Chromium, pinned restart, invalid evidence')
