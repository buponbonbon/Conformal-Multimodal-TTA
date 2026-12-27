# RUN 310 Check locked gates, references, manuscript, paired aggregate explorer, local-only service archive and hashes. HOLD publication if gate unresolved.
from paperbuild import build
from pathlib import Path
import csv,sys,subprocess,json,zipfile,hashlib,tempfile
from playwright.sync_api import sync_playwright
out=Path('results/E'+sys.argv[1])
def load(id):
    with open('results/E'+id+'/curve.csv') as f:
        return {(r['source']+' · '+r['split'],int(r['budget'])):[int(r['lo']),int(r['hi'])] for r in csv.DictReader(f)}
checks=[('270b',5274,1076),('278',3749,1216),('279',2785,1399),('280',1916,1577),('281',1916,1577),('284',1267,1687),('285',797,1765),('286b',354,2039)]
for id,width,closed in checks:
    results=load(id)
    assert len(results)==2376 and sum(h-l for l,h in results.values())==width and sum(h==l for l,h in results.values())==closed
base=load('270b')
data={}
for (name,b),(l,h) in results.items():
    a,z=base[name,b]
    assert a<=l<=h<=z
    data.setdefault(name,[]).append([b,a,z,l,h])
template=Path('v2/report.template').read_text()
for old,new in [('E270b / E271','V3 · E286b / E286c'),('Chứng thư v1 giúp thu hẹp khoảng đến đâu?','So sánh v2 với phương án kết hợp ngoại tuyến'),('6.524 → 5.274','5.274 → 354'),('+67','+963'),('1.300 /','337 /'),('Neo đơn điệu tại 716','V2 · E270b'),('Thêm tập hàng và thời hạn xung đột','V3 · nhóm bậc cao và LP'),('ở E271.','ở E286c. Bản này dùng chứng thư v1 và LP, tách biệt với dịch vụ API.'),('===716','===512')]:
    template=template.replace(old,new)
html=template.replace('__DATA__',json.dumps(data).replace('<','\\u003c'))
(out/'frontier.html').write_text(html)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content(html)
    for width in (390,1280):
        page.set_viewport_size(dict(width=width,height=900))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate("""()=>names.every(name=>{
          source.value=name
          return data[name].every(([b,l,h,u,v],i)=>{
            slide.value=i;render()
            const fmt=(x,y)=>x===y?String(x):x+' – '+y
            return $('amount').textContent===String(b)&&$('base').textContent===fmt(l,h)&&$('final').textContent===fmt(u,v)
          })
        })""")
    browser.close()
build(out)
text=subprocess.check_output(['pdftotext',str(out/'main.pdf'),'-']).decode()
for token in ['2039','1.162','1.179','Satoh','1,801']:assert token in text,token
items=['v3/'+n for n in ['data.py','engine.py','auditcheck.py','storage.py','service.py','dashboard.html','dashboard.js','requirements.txt','README.md','DECISION.md']]
items+=['budgetlab/'+name+'.py' for name in ['portfolio','prelabel','ceiling','tangent','envelope','checkproof']]
with zipfile.ZipFile(out/'frontier-local.zip','w',zipfile.ZIP_DEFLATED) as z:
    for name in items:z.write(name)
with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(out/'frontier-local.zip') as z:
    z.extractall(folder)
    subprocess.run([sys.executable,'-c',"""import sys
sys.path.insert(0,'v3')
from service import create,solve,validate
a=dict(labels=[0,1],pairs=[[[1,2],[2,1]]])
validate(dict(dataset='demo',model='one',archive=a,proof=solve(a,1)))
"""],cwd=folder,check=True)
with (out/'SHA256SUMS').open('w') as f:
    for name in ('main.pdf','frontier-local.zip','frontier.html'):
        print(hashlib.sha256((out/name).read_bytes()).hexdigest(),name,file=f)
print('PASS research artifacts and local package. HOLD publication, priority, standalone lifetime and fixed-budget replacement')
