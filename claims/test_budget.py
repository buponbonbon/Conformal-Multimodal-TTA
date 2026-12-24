"""Combined E040 runner. Run once at project root after registering a new ID."""
from pathlib import Path
import json,sys,subprocess,csv,hashlib
from playwright.sync_api import sync_playwright
from fragility import claims

out=Path('results/E040')
out.mkdir()
html=Path('claims/budget.html').read_text().replace('/*ENGINE*/',Path('claims/engine.js').read_text()+'\n'+Path('claims/frontier.js').read_text())
Path('claims/ClaimAudit-v2.html').write_text(html)
with open('results/E038/budgets.csv') as f:
    estimates={(row['dataset'],row['B'],row['A']):row for row in csv.DictReader(f) if row['r']=='1'}
with open('results/E034/pairs.csv') as f:
    ref=list(csv.DictReader(f))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in (390,1280):
        page=browser.new_page(viewport={'width':width,'height':960},offline=True)
        page.set_default_timeout(12000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        def offline(route):
            if route.request.url=='https://audit.test/':
                route.fulfill(status=200,content_type='text/html; charset=utf-8',body=html)
            else:
                errors.append(route.request.url)
                route.abort()
        page.route('**/*',offline)
        page.goto('https://audit.test/')
        def upload(field,obj):
            page.set_input_files('#'+field,dict(name='input.json',mimeType='application/json',buffer=json.dumps(obj).encode()))
            page.wait_for_function("field=>!document.getElementById(field).value",arg=field)
        def fits():
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        fits()
        demo=json.loads(page.text_content('#format'))
        page.click('#suggest')
        page.click('#one')
        assert '5 / 10' in page.inner_text('#progress')
        with page.expect_download() as dl:
            page.click('#save')
        report=json.loads(dl.value.path().read_text())
        page.click('#undo')
        assert '4 / 10' in page.inner_text('#progress')
        upload('replay',report)
        assert 'Khớp báo cáo' in page.inner_text('#notice')
        legacy=page.evaluate("""async x=>{
           delete x.checksum;delete x.plan;delete x.capacity;x.version=1
           x.checksum=await digest(x);return x
        }""",report)
        upload('replay',legacy)
        assert 'Khớp báo cáo' in page.inner_text('#notice')
        forged_plan=page.evaluate("""async x=>{
           delete x.checksum;x.plan.best=99999
           x.checksum=await digest(x);return x
        }""",report)
        upload('replay',forged_plan)
        assert 'Dự toán không khớp' in page.inner_text('#notice')
        upload('replay',dict(report,r=0))
        assert 'bị thay đổi' in page.inner_text('#notice')
        forged=page.evaluate("""async x=>{
           delete x.checksum
           x.result.best.margin+=1
           x.checksum=await digest(x)
           return x
        }""",report)
        upload('replay',forged)
        assert 'không khớp' in page.inner_text('#notice')
        upload('file',dict(demo,reviewed=[None]*10))
        assert 'hai lớp' in page.inner_text('#decision')
        upload('replay',report)
        assert 'Khác dữ liệu' in page.inner_text('#notice')
        upload('file',dict(demo,y=[1]*10))
        assert page.is_disabled('#save')
        upload('file',dict(demo,B=[0]))
        assert page.is_disabled('#save')
        tests=0
        for row,(ds,B,A,y,b,a) in zip(ref,claims(Path(sys.argv[1])),strict=True):
            if ds=='RSNA_clean':continue
            estimate=estimates[ds,B,A]
            target=int(row['lose_001'])
            page.fill('#r','1')
            upload('file',dict(A=a.tolist(),B=b.tolist(),y=y.tolist()))
            cost=int(estimate['best_case'])
            assert page.evaluate('current.plan.best')==cost
            assert page.evaluate('current.plan.prior')==(int(estimate['known_answer']) if estimate['known_answer'] else None)
            page.fill('#capacity',str(cost-1))
            assert 'Không đủ' in page.inner_text('#budgetStatus')
            page.fill('#capacity',str(cost))
            assert 'Có thể đạt' in page.inner_text('#budgetStatus')
            fits()
            page.click('#zero')
            assert page.evaluate('current.plan.best===null||current.plan.best>=current.capacity-1')
            page.click('#undo')
            assert page.evaluate('current.plan.best')==cost
            page.fill('#r','0')
            upload('file',dict(A=a.tolist(),B=b.tolist(),y=y.tolist(),reviewed=y.tolist()))
            assert not page.inner_text('#notice'),page.inner_text('#notice')
            for r in sorted({0,target,max(0,target-1)}):
                page.fill('#r',str(r))
                assert page.evaluate('current!==null && current.r===Number(document.getElementById("r").value)')
                assert page.evaluate('!current.result.blocker')==(r<target)
                fits()
                tests+=1
        assert not errors,errors
        result=dict(chromium=browser.version,width=width,budget_cases=6,v1_replay=True,threshold_checks=tests,offline=True,errors=errors,
                    tamper_and_recomputed_checksum_rejected=True,sha256=hashlib.sha256(html.encode()).hexdigest())
        (out/f'web{width}.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result,flush=True)
        page.close()
    browser.close()
