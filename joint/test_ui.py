from pathlib import Path
import json,hashlib
from playwright.sync_api import sync_playwright
from measure_joint import samples
out=Path('results/E044')
out.mkdir()
code='\n'.join(Path(x).read_text() for x in ['claims/engine.js','claims/frontier.js','joint/joint.js'])
html=Path('joint/template.html').read_text().replace('/*CODE*/',code)
Path('joint/SharedAudit.html').write_text(html)
expected={r['dataset']:r for r in json.loads(Path('results/E043/joint.json').read_text()) if r['r']==1}
tables=list(samples())
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in (390,1280):
        p=browser.new_page(viewport={'width':width,'height':900},offline=True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda req:errors.append(req.url))
        p.set_default_timeout(30000)
        p.set_content(html)
        assert p.evaluate('plan.possible && !state.some(Boolean)')
        for i,v in enumerate(p.evaluate('sample.y'),1):
            p.fill('#id',str(i))
            p.click('#one' if v else '#zero')
        assert p.evaluate('state.every(Boolean)')
        p.click('#undo')
        assert p.evaluate('log.length===9')
        for ds,(y,b,a,c) in tables:
            p.set_input_files('#file',dict(name='test.json',mimeType='application/json',buffer=json.dumps(dict(A=a,B=b,C=c,y=y)).encode()))
            p.wait_for_function("!document.querySelector('#file').value")
            e=expected[ds]
            assert p.evaluate('[plan.lower,plan.upper]')==[e['lower'],e['upper']]
            p.fill('#budget',str(e['upper']))
            assert 'Đủ cho' in p.inner_text('#note')
            assert p.evaluate('!state.some(Boolean)')
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
            p.fill('#budget',str(e['lower']-1))
            assert 'Dưới' in p.inner_text('#note')
            with p.expect_download() as dl:p.click('#save')
            report=json.loads(dl.value.path().read_text())
            assert len(report['plannedCases'])==e['upper'] and not any(report['certified_BA_BC'])
        assert not errors,errors
        result=dict(width=width,version=browser.version,matched=list(expected),errors=errors,sha256=hashlib.sha256(html.encode()).hexdigest())
        (out/f'web{width}.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result,flush=True)
        p.close()
    browser.close()
