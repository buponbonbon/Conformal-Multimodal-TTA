from core import *
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
code='\n'.join(Path(x).read_text() for x in ['claims/engine.js','claims/frontier.js','joint/joint.js','stress/map.js'])
panel="""<article><h2>Độ bền khi đọc hết</h2>
<p>Giả sử tất cả nhãn cũ được xác nhận. Tại mỗi mức chênh lệch, bảng cho biết số lỗi nhỏ nhất làm mất bảo đảm. Số 0 nghĩa là không đạt ngay cả khi không sai nhãn nào. Đây là mô phỏng riêng, không đổi kế hoạch hay bằng chứng đã đọc.</p>
<label>Số lỗi còn lại <input type="number" min="0" value="1" id="radius"></label>
<div id="curve" aria-live="polite"></div></article>"""
html=Path('joint/template.html').read_text().replace('/*CODE*/',code).replace('<main>',panel+'<main>').replace('plan=null;log=[]','census=null;renderMap();plan=null;log=[]').replace('   refresh()',"""   census={n:x.y.length,first_failure_bp:Object.fromEntries([0,50,100,200,300].map(bp=>[bp,ds.map(d=>firstFailure(d,x.y,bp))]))}
   renderMap()
   refresh()""").replace('const report={source','const report={census,source').replace("$('demo').onclick=","$('radius').oninput=renderMap\n$('demo').onclick=")
Path('stress/Review.html').write_text(html)
expected=json.loads(Path('results/E046/summary.json').read_text())
count=0
with sync_playwright() as pw,TemporaryDirectory() as tmp:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [390,1280]:
        p=b.new_page(viewport=dict(width=width,height=900),offline=True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_content(html)
        for i,(name,y,s,D) in enumerate(cxr()):
            data=dict(zip(['B','A','C'],s.tolist()),y=y.tolist())
            p.evaluate("data=>load(data,'Test')",data)
            assert not p.locator('#alert').inner_text()
            k=min(expected[i]['first_failure_bp']['100'])
            for r in [k-1,k]:
                p.fill('#radius',str(r))
                assert ('Không đạt' in p.locator('#curve p').nth(2).inner_text())==(r==k)
            p.fill('#budget','300')
            with p.expect_download() as capture:p.click('#save')
            path=Path(tmp)/'download'
            capture.value.save_as(path)
            got=json.loads(path.read_text())['census']
            assert got['first_failure_bp']==expected[i]['first_failure_bp']
            count+=10
        assert not errors
        p.close()
    b.close()
save(52,dict(matches=count,widths=[390,1280],export=True))
