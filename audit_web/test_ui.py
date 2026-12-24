from pathlib import Path
from playwright.sync_api import sync_playwright
import json
out=Path("results/E032")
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
        page.check('#free')
        valid()
        assert page.is_disabled('#suggest') and 'Chưa xác minh' in page.inner_text('#status')
        page.select_option('#case','3')
        page.click('#keep')
        valid()
        assert 'Chưa xác minh' not in page.inner_text('#status')
        assert not errors,errors
        (out/f'{width}.json').write_text(json.dumps(dict(width=width,chromium=browser.version,passed=True,errors=errors))+'\n')
    browser.close()

import random,subprocess,itertools
rng=random.Random(3201)
cases=[]
for i in range(100):
    d={key:[[rng.randrange(5) for _ in range(8)] for _ in range(3)] for key in ('A','B')}
    d.update(y=[0,1]*4,paired=bool(i%2))
    lock={j:bool(rng.randrange(2)) for j in rng.sample(range(8),i%7)}
    cases.append((d,lock))
res=json.loads(subprocess.check_output(['node','-e',"""
const a=require('./audit_web/core.js')
console.log(JSON.stringify(JSON.parse(require('fs').readFileSync(0,'utf8')).map(([d,l])=>a(d,null,l))))
"""],input=json.dumps(cases).encode()))
err=0
for (d,lock),r in zip(cases,res):
    def direct(y):
        pairs=[(i,j) for i in range(8) for j in range(8) if y[i]>y[j]]
        def auc(row):
            return sum((row[i]>row[j])+.5*(row[i]==row[j]) for i,j in pairs)/len(pairs)
        a,b=[[auc(row) for row in d[key]] for key in ('A','B')]
        def omit(x,i):return sum(v for j,v in enumerate(x) if i!=j)/(3-(i>=0))
        panels=[(-1,-1)]+[(i,i if d['paired'] else -1) for i in range(3)]
        if not d['paired']:panels.extend([(-1,i) for i in range(3)])
        return [r['sign']*(omit(b,j)-omit(a,i)) for i,j in panels]
    scores=[s for z in itertools.product((0,1),repeat=8) if 0<sum(z)<8
            and all(z[j]==d['y'][j]^v for j,v in lock.items()) for s in direct(z)]
    for key,fn in [('lo',min),('hi',max)]:
        v=r[key]
        assert not set(v['flip']).intersection(lock)
        z=[x^lock.get(i,False)^(i in v['flip']) for i,x in enumerate(d['y'])]
        err=max(err,abs(fn(scores)-v['value']),abs(direct(z)[v['panel']]-v['value']))
assert err<=1e-10
(out/'unrestricted.json').write_text(json.dumps(dict(states=len(cases),error=err))+'\n')
