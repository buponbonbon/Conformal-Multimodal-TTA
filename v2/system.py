"""Local integration test. No packet, digest, individual row or browser trace is exported."""
import numpy as np
from scipy.stats import rankdata
from pathlib import Path
from hashlib import sha256
from playwright.sync_api import sync_playwright
from test_history import *
from history import restore

with TemporaryDirectory() as tmp, sync_playwright() as pw:
    rng=np.random.default_rng(27003)
    with running(tmp+'/a') as call:
        for line in Path('results/E244/fit.txt').read_text().splitlines():
            name,*_,expected=line.split()
            with np.load('/tmp/scores244/'+name+'.npz') as raw:
                S,Y=raw['S'],raw['y']
            assert sha256(S.tobytes()+Y.tobytes()).hexdigest()==expected
            for split in (0,1):
                ix=rng.choice(1024,8,replace=False)+1024*split
                scores=(2*rankdata(S[:10,ix],axis=1)).astype(int)
                a=dict(labels=Y[ix].tolist(),pairs=scores.reshape(5,2,8).tolist())
                receipt=call('/audits',dict(archive=a))
        data=call()
        assert len(data['events'])==len(data['objects'])==36
    restore(tmp+'/b',data,receipt['head'])
    with server(tmp+'/b') as http:
        Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        page=browser.new_page()
        page.set_default_timeout(10000)
        page.goto('http://127.0.0.1:'+str(http.server_port))
        page.click('#history')
        page.wait_for_selector('#entries')
        assert page.locator('#entries option').count()==36
        for _,key,_,_ in data['events']:
            p=data['objects'][key]['proof']
            page.select_option('#entries',key)
            page.click('#load')
            page.wait_for_selector('#view')
            assert page.inner_text('#state').endswith(key)
            for b in range(9):
                state=page.evaluate('b=>{document.querySelectorAll("#chart button")[b].click();return [document.querySelector("#result").textContent, document.querySelectorAll("#list li").length]}',b)
                assert int(state[0].split()[0])==p['frontier'][b]['count']
                assert state[1]==sum(x['first']<=b<=x['last'] for x in p['conflicts'])
        browser.close()
        http.shutdown()
print('PASS 18 sources 36 subpanels n8 m5 324 budgets API SQLite restore Chromium')
