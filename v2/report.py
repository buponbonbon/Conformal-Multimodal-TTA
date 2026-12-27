from pathlib import Path
import csv,json
from playwright.sync_api import sync_playwright

rows={}
with open('results/E270b/curve.csv') as f:
    for r in csv.DictReader(f):
        key=r['source']+' · '+r['split']
        rows.setdefault(key,[]).append([int(r[x]) for x in ('budget','base_lo','base_hi','lo','hi')])
cells=[x for series in rows.values() for x in series]
assert len(rows)==36 and all(len(series)==66 for series in rows.values())
assert [sum(x[i+1]-x[i] for x in cells) for i in [1,3]]==[6524,5274]
assert [sum(x[i+1]==x[i] for x in cells) for i in [1,3]]==[1009,1076]
template=Path('v2/report.template').read_text()
target=Path('results/E270e/frontier.html')
target.write_text(template.replace('__DATA__',json.dumps(rows).replace('<','\\u003c')))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.set_content(target.read_text())
    for width in (390,1280):
        page.set_viewport_size(dict(width=width,height=900))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.evaluate("""()=>names.every(n=>{
          source.value=n
          return data[n].every(([b,l,h,u,v],i)=>{
            slide.value=i;render()
            const fmt=(x,y)=>x===y?String(x):x+' – '+y
            return $('amount').textContent===String(b)&&$('base').textContent===fmt(l,h)&&$('final').textContent===fmt(u,v)
                &&plot.querySelectorAll('polygon').length===2
          })
        })""")
    browser.close()
print('PASS 2376 linked budget states at 390 and 1280 px. Totals match E270b')
