from pathlib import Path
from playwright.sync_api import sync_playwright
import json
out=Path("results/E026")
out.mkdir()
html=Path('audit_web/index.html').read_text().replace('<script src="core.js"></script>', '<script>'+Path('audit_web/core.js').read_text()+'</script>')
path=Path('/tmp/auroc.html')
path.write_text(html)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in (390,1280):
        page=browser.new_page(viewport=dict(width=width,height=920),offline=True)
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('request',lambda r: errors.append(r.url) if r.url.startswith('http') else None)
        page.set_content(html)
        page.set_default_timeout(3000)
        def valid():
            assert not page.inner_text('#warn') and page.inner_text('#span')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        def upload(d):
            page.set_input_files('#file',dict(name='sample.json',mimeType='application/json',buffer=json.dumps(d).encode()))
            page.wait_for_function("document.querySelector('#file').value===''")
        valid()
        page.click('#suggest')
        assert page.inner_text('#reason')
        d=json.loads(page.text_content('#format'))
        for bad in [dict(d,A=[d['A'][0]]),dict(d,B=[[0],[]])]:
            upload(bad)
            assert page.inner_text('#warn') and page.is_disabled('#save')
        upload(dict(d,paired=False))
        valid()
        page.fill('#k','6')
        assert page.inner_text('#warn')
        page.fill('#k','1')
        page.click('#keep')
        page.click('#fix')
        valid()
        page.click('#suggest')
        assert 'Không có ca' in page.inner_text('#reason')
        page.click('#fix')
        assert page.inner_text('#warn') and page.is_disabled('#save')
        page.click('#undo')
        valid()
        with page.expect_download() as dl:
            page.click('#save')
        report=json.loads(dl.value.path().read_text())
        assert report['review']==[dict(id=1,corrected=False),dict(id=2,corrected=True)]
        assert not errors,errors
        (out/f'{width}.json').write_text(json.dumps(dict(width=width,chromium=browser.version,passed=True,errors=errors))+'\n')
    browser.close()
