import sys
from playwright.sync_api import sync_playwright
from test_history import *
from copy import deepcopy
from pathlib import Path

k=int(sys.argv[1])
with TemporaryDirectory() as tmp, server(tmp+'/db') as http, sync_playwright() as pw:
    t=Thread(target=http.serve_forever,daemon=True)
    t.start()
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.set_default_timeout(5000)
    page.goto('http://127.0.0.1:'+str(http.server_port))
    if k==265:
        for a in panels(k,20,7,4):
            obj=dict(archive=a,proof=solve(a))
            assert page.evaluate('async ([o,id])=>await replay(o,id)',[obj,digest(obj)])==obj['proof']
        print('PASS Chromium independent replay 20 packets')
    if k==266:
        for a in panels(k,10,6,4):
            for field in ('archive','version','flips','frontier','conflicts','minimum'):
                obj=dict(archive=a,proof=solve(a))
                obj['proof'][field]=None
                assert page.evaluate('async ([o,id])=>{try{await replay(o,id);return false}catch{return true}}',[obj,digest(obj)])
        print('PASS Chromium 60 mutated proofs rejected with recomputed ids')
    if k==267:
        for width in (390,1280):
            page.set_viewport_size(dict(width=width,height=900))
            page.click('#demo')
            page.wait_for_selector('#view')
            page.click('#history')
            page.wait_for_selector('#entries')
            page.click('#load')
            page.wait_for_selector('#view')
            for b in range(7):
                page.locator('#chart button').nth(b).click()
                assert page.inner_text('#amount')==str(b)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.locator('#chart button').first.click()
            page.locator('summary').first.click()
            assert page.locator('details[open]').count()==1
            page.screenshot(path=str(Path('results/E267')/f'web-{width}.png'),full_page=True)
        print('PASS demo history reload 14 interactive budgets 2 widths 2 explanations')
    browser.close()
    http.shutdown()
