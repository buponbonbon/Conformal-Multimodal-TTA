# RUN 503b Offline HTML content test in Chromium without navigating to a local file.
# RUN 503 Single file local demonstration of Section S14. Require 7/9 and 3/3 offline at budget six.
from pathlib import Path
import sys,json,zipfile
from playwright.sync_api import sync_playwright,expect
out=Path('results/E'+sys.argv[1])
a=json.loads(Path('results/E496/witness.json').read_text())[0]
p=dict(known=[1]*3+[0]*4,labels=a['visible']+[0]*4,cost=a['prices'],pairs=a['scores'],errors=1,reviewErrors=0)
(out/'example.json').write_text(json.dumps(p))
with zipfile.ZipFile('results/E501c/web.zip') as z:
    read=lambda k:z.read('v9/'+k).decode()
    s=read('index.html').replace('<link rel="stylesheet" href="/style.css">','<style>'+read('style.css')+'</style>')
    s=s.split('<details><summary>Kiểm tra')[0]+'<p class="note">Bản ngoại tuyến · Không kết nối SQLite hoặc máy chủ. Bốn nhãn ẩn đặt bằng 0 cho đường hồi cứu. RQ6 xét mọi kịch bản.</p><p id="status" role="status"></p></main>'
    ui=read('ui.js')
    ui=ui[:ui.index('async function request')]+ui[ui.index('wrap(reset)()'):]
    ui=ui.replace("await (await fetch('/example')).json()",json.dumps(p)).replace("MÔ PHỎNG',21","MÔ PHỎNG',6")
    s+=''.join('<script>'+v+'</script>' for v in [read('check.js'),read('cover.js'),ui])+'</html>'
f=out/'audit.html';f.write_text(s)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w in [390,1280]:
        page=browser.new_page(viewport=dict(width=w,height=920),offline=True)
        page.set_content(f.read_text())
        expect(page.locator('#match')).to_contain_text('Thích nghi 7 · Cố định 9')
        expect(page.locator('#slack')).to_contain_text('Thích nghi 3 · Cố định 3')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.locator('#budget').press('Home')
        expect(page.locator('#match')).to_contain_text('Thích nghi 0 · Cố định 0')
    browser.close()
print('PASS offline 390/1280, exact 7 and 9, relaxed 3 and 3')
