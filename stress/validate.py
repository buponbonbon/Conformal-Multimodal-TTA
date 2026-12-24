from core import *
from itertools import product
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory

# Build from frozen E052 without mutating earlier artifacts.
base=Path('stress/Review.html').read_text()
panel="""<article><h2>Lập kế hoạch theo tỷ lệ lỗi</h2>
<p>Δ &gt; 0,01. Chỉ xét kịch bản xác nhận nhãn cũ. Trần lỗi là phần nguyên của tỷ lệ nhân số ca đã kiểm. Tăng số ca có thể tăng cả trần lỗi.</p>
<label>Điểm cơ bản (100 = 1%) <input type="number" min="0" max="10000" value="100" id="bps"></label>
<button id="runRate">Kiểm tra</button><p id="resultRate" aria-live="polite"></p>
<small>Xuất JSON để lấy danh sách ca theo tỷ lệ. Nhật ký bên dưới vẫn dùng đúng một lỗi. Công cụ giới hạn tìm kiếm, chưa rõ không có nghĩa là bất khả thi.</small></article>"""
script=Path('stress/rate.js').read_text()+"""
let historyY,ratePlan
function resetRate(){ratePlan=null;$('resultRate').textContent=''}
$('bps').oninput=resetRate
$('runRate').onclick=()=>{
 resetRate()
 if(!plan)return
 try{
   ratePlan=proportionalAudit(ds,historyY,$('bps').valueAsNumber,Math.min(...census.first_failure_bp[100]),plan.lower||0)
   const x=ratePlan
   $('resultRate').textContent=x.status==='excluded'?'Loại mọi ngân sách theo nhãn cũ.':x.status==='feasible'?'Phương án đủ: '+x.images+' ca, tối đa '+x.r+' lỗi. Cận dưới: '+x.lower+'.':'Chưa xác định. Cận dưới: '+x.lower+'.'
 }catch(e){$('resultRate').textContent=e.message}
}
"""
html=base.replace('<main>',panel+'<main>').replace('const sample=',script+'\nconst sample=').replace('census=null;renderMap();','resetRate();historyY=x?.y;census=null;renderMap();').replace('const report={census','const report={ratePlan,census')
Path('stress/RateAudit.html').write_text(html)
out={}
with sync_playwright() as pw,TemporaryDirectory() as tmp:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width in [390,1280]:
        p=b.new_page(viewport=dict(width=width,height=900),offline=True)
        p.set_content(html)
        for name,y,s,D in cxr():
            p.evaluate("data=>load(data,'Test')",dict(zip(['B','A','C'],s.tolist()),y=y.tolist()))
            assert not p.locator('#alert').inner_text()
            p.fill('#budget','300')
            for bp in ([10,50]+list(range(100,201,5)) if width==1280 and name=='RSNA' else [100,200]):
                p.fill('#bps',str(bp))
                p.click('#runRate')
                with p.expect_download() as capture:p.click('#save')
                path=Path(tmp)/'download'
                capture.value.save_as(path)
                row=json.loads(path.read_text())['ratePlan']
                if row['status']=='feasible':
                    mask=np.zeros(len(y),bool)
                    mask[np.array(row.pop('cases'))-1]=True
                    assert mask.sum()==row['images'] and row['r']==mask.sum()*bp//10000
                    assert all(passes(d,y,mask,row['r']) for d in D)
                if name=='RSNA' and bp==100:assert row['images']==14688
                if bp==200 or name=='Kermany':assert row['status']=='excluded'
                if bp in out.get(name,{}):assert out[name][bp]==row
                out.setdefault(name,{})[bp]=row
        if width==390:
            rng=np.random.default_rng(5601)
            Z=np.array(list(product([0,1],repeat=8)))
            k=Z.sum(1)
            for j in range(100):
                y=rng.permutation([0,1]*4)
                s=rng.integers(0,6,(3,8))
                s[0]+=rng.integers(0,10)*y
                a=(rankdata(s,axis=1)*2).astype(int)
                D=a[0]-a[1:]
                bad=Z[(50*(Z@D.T).min(1)<=k*(8-k))]
                bp=int(rng.integers(0,3001))
                safe=np.all(Z@(bad!=y).T>(bp*k//10000)[:,None],axis=1)
                row=p.evaluate('([D,y,bp])=>proportionalAudit(D,y,bp,Math.min(...D.map(d=>firstFailure(d,y,100))),0)',[D.tolist(),y.tolist(),bp])
                if row['status']=='excluded':assert not safe.any()
                if row['status']=='feasible':assert safe[sum(1<<(8-i) for i in row['cases'])]
            out['toy']=100
        p.close()
    b.close()
save(56,out)
