# RUN 375 Real Chromium desktop and mobile. Full local solve, change costs and error budget, export, authenticated save, encrypted backup, pinned restore, reject altered and unauthorized records.
import api,json,secrets,threading,time,tempfile,socket,uvicorn,urllib.request,urllib.error
from contextlib import contextmanager
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
from planner import verify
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
    token=secrets.token_hex(32);key=secrets.token_bytes(32)
    db=api.Store(tmp+'/live',key)
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport=dict(width=1280,height=940))
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    with launch(db) as url:
        page.goto(url)
        expect(page.locator('#source')).to_contain_text('MÔ PHỎNG')
        page.screenshot(path='/tmp/v7desk.png',full_page=True)
        page.locator('#budget').press('Home');expect(page.locator('#money')).to_have_text('0')
        page.locator('#budget').press('End');expect(page.locator('#threshold')).to_contain_text('trần')
        page.locator('#errors').press('Home');expect(page.locator('#radius')).to_have_text('0')
        page.locator('#prices input').first.fill('6')
        page.locator('#prices input').first.press('Tab')
        with page.expect_download() as info:page.click('#download')
        packet=json.loads(info.value.path().read_text())
        assert packet['input']['cost'][0]==6 and verify(packet)
        page.locator('summary').last.click()
        page.fill('#token',token);page.click('#save')
        expect(page.locator('#status')).to_contain_text('và lưu')
        pin=db.head
        assert pin in page.locator('#pin').inner_text()
        bad=dict(packet,frontier={})
        for data,user,code in [(packet,'wrong',401),(bad,token,422)]:
            try:urllib.request.urlopen(urllib.request.Request(url+'/api/v7/plans',json.dumps(data).encode(),headers={'Authorization':'Bearer '+user}))
            except urllib.error.HTTPError as err:assert err.code==code
            else:raise AssertionError
        assert len(db.events('local',0,100))==1
        assert db.backup(tmp+'/snap')==pin
    try:api.Store(tmp+'/snap',key,'0'*64)
    except ValueError:pass
    else:raise AssertionError
    with launch(api.Store(tmp+'/snap',key,pin)) as url:
        page.set_viewport_size(dict(width=390,height=844))
        page.goto(url)
        expect(page.locator('#source')).to_contain_text('MÔ PHỎNG')
        page.screenshot(path='/tmp/v7mobile.png',full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('summary').last.click()
        page.fill('#token',token);page.click('#history')
        page.locator('#events button').first.click()
        expect(page.locator('#status')).to_contain_text('toàn bộ')
        assert page.evaluate('packet()')==packet
    assert not errors,errors
    browser.close()
print('PASS Chromium desktop/mobile, export, replay, backup, checkpoint, access control, tamper rejection')
