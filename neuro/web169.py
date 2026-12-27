from verify_plan import *
from pathlib import Path
from playwright.sync_api import sync_playwright
rng=np.random.default_rng(16901)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=browser.new_page(viewport={'width':390,'height':844})
 p.set_content(Path('neuro/StopAudit.html').read_text())
 p.fill('#table','1 1 ?\n.25 0 ?\n.5 .25 ?\n.5 0 1\n.75 .5 1')
 p.click('#run')
 with p.expect_download() as download:p.click('#download',timeout=3000)
 c=json.load(open(download.value.path()))
 assert check(c)==2
 c['quarters']=1
 try:check(c)
 except ValueError:pass
 else:raise AssertionError
 p.fill('#table','1 0 ?')
 assert p.locator('#twoStep').is_hidden()
 for t in range(1001):
    k=24 if t==1000 else 2+t%7
    rows=np.column_stack((rng.integers(0,5,(k+2,2))/4,[-1]*k+[1,0]))
    rows[0,0]=rows[1,1]=1
    c=p.evaluate('r=>twoPlan(r)',rows.tolist())
    best=check(c)
    assert frontier(*rows[:,:2].T,rows[:,2].astype('i'),True)[1]==best
 browser.close()
print('1000 random tied panels plus k24 matched. JSON witness and tamper rejection passed.')
