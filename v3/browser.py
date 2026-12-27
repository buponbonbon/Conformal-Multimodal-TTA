# RUN 303b Post-review full web interaction 4100 states.
# RUN 305b Post-review end-to-end browser times with signed challenge and two screen sizes.
# RUN 302c Repeat demo after receipt verification fix.
# RUN 302b Retry E302 with locator text wait instead of CSP-incompatible test evaluator. No policy change.
# RUN 302 Synthetic UI demo, signature and independent replay, invalid pin, history, JSON CSV and printed PDF at 390 and 1280.
# RUN 303 Both full sizes, local file input, check all budgets and reject changed claims and false expiry in browser.
# RUN 305 Wall time across real browser jobs, replay and render, two sizes and both widths, 3 repetitions each.
import sys,csv,json
from client import *
from data import panels
from playwright.sync_api import sync_playwright
import numpy as np

k=int(sys.argv[1][:3])
times=[]
out=Path('results/E'+sys.argv[1])
with running() as (c,tokens,store),sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.set_default_timeout(18000)
    page.on('pageerror',lambda e:print('JS',str(e)[:120]))
    page.goto(str(c.base_url))
    page.fill('#token',tokens[0])
    page.fill('#pin',store.pub.public_bytes_raw().hex())
    for width in (390,1280):
        page.set_viewport_size(dict(width=width,height=950))
        if k==302:
            page.click('#demo')
            page.wait_for_selector('#result')
            assert 'chữ ký' in page.inner_text('#verified')
            for id in ('csv','json'):
                with page.expect_download() as dl:page.click('#'+id)
                content=dl.value.path().read_text()
                if id=='csv':assert len(content.splitlines())==6
                else:verify(json.loads(content)['archive'],json.loads(content)['proof'])
            assert page.pdf().startswith(b'%PDF')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            page.locator('#result').screenshot(path=str(out/f'demo-{width}.png'))
            page.click('#history')
            page.wait_for_selector('#past')
            page.select_option('#past',index=1)
            page.wait_for_selector('#result')
            page.fill('#pin','0'*64)
            page.click('#demo')
            page.locator('#state').filter(has_text='Từ chối').wait_for()
            assert page.locator('#result').is_hidden()
            page.fill('#pin',store.pub.public_bytes_raw().hex())
            continue
        for m in (10,20):
            name,s,y,d,obj=next(panels(m))
            data=dict(dataset='panel',model='m'+str(m),archive=archive(s,y,m))
            for _ in range(3 if k==305 else 1):
                page.set_input_files('#file',dict(name='a.json',mimeType='application/json',buffer=json.dumps(data).encode()))
                t=time.perf_counter()
                page.click('#submit')
                page.wait_for_selector('#result')
                times.append(time.perf_counter()-t)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                key=page.inner_text('#id').split()[0]
                packet=store.read('p',key)
                if k==303:
                    assert page.evaluate("""p=>{
                     const s=document.querySelector('#budget')
                     for(let b=0;b<=1024;b++){
                       s.value=b;s.oninput()
                       if(parseInt(document.querySelector('#low').textContent)!==p.proof.lo[b]||
                          parseInt(document.querySelector('#high').textContent)!==p.proof.hi[b])return false
                     }
                     for(const field of ['hi','cuts']){
                       const q=structuredClone(p)
                       if(field==='hi')q.proof.hi[1024]=0
                       else q.proof.cuts[0][1]=1024
                       try{replay(q);return false}catch{}
                     }
                     return true
                    }""",packet)
    browser.close()
if k==302:print('PASS demo and exports, history, invalid pin, two widths')
elif k==303:print('PASS 4100 UI states, 8 negative replay cases')
else:
    (out/'seconds.json').write_text(json.dumps(times))
    print('PASS 12 browser jobs submit through rendering p50 %.3fs p95 %.3fs'%tuple(np.percentile(times,[50,95])))
