import json,random,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from interval import plan
out=Path('results')/sys.argv[1]
out.mkdir()
expected=json.loads(Path('results/E099/toy.json').read_text())
rng=random.Random(9901)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page()
 p.set_content(Path('metric/Joint.html').read_text())
 p.click('#run')
 p.wait_for_function('!document.querySelector("#run").disabled')
 print(p.inner_text('#result'),flush=True)
 with p.expect_download() as e:p.click('#save',timeout=4000)
 obj=json.loads(e.value.path().read_text())
 demo=p.evaluate('sample')
 assert plan(demo['B'],demo['A'],demo['y'],1)['size']==obj['size']
 (out/'example.json').write_text(json.dumps(obj)+'\n')
 p.evaluate('void (window.execute=Function(document.querySelector("#source").textContent+";return common")())')
 for j in range(90):
  n=8
  B=[1]+[rng.randrange(5)/4 for _ in range(n-1)]
  A=[rng.randrange(5)/4 for _ in range(n-1)]+[1]
  y=[rng.randrange(2) for _ in range(n)] if j%2 else [int(v>=.5) for v in B]
  x=dict(B=B,A=A,y=y)
  R=p.evaluate('x=>[0,1,2].map(r=>execute(x,r))',x)
  for r,o in enumerate(R):
   assert o.get('size')==expected[3*j+r][2],(j,r,o)
   if o.get('size'):
    from interval import groups,fb,auc
    states=[y[i] if i+1 in o['cases'] else -1 for i in range(n)]
    assert auc['margin'](groups(B,A,y)[0],states,r,1,100)>0
    T=set(fb['candidates'](fb['compress']([int(v>=.5) for v in B],[int(v>=.5) for v in A],states),r))
    assert all(fb['slack'](T,u,v)>0 for u,v in [(1,4),(4,1)])
  if j==0:
   p.set_input_files('#file',dict(name='test.json',mimeType='application/json',buffer=json.dumps(x).encode()))
   p.click('#run')
   p.wait_for_function('!document.querySelector("#run").disabled')
   assert p.inner_text('#headline')==R[1]['status']
 for width in [390,1280]:
  p.set_viewport_size({'width':width,'height':830})
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 (out/'summary.json').write_text(json.dumps(dict(matches=len(expected),browser=b.version,widths=[390,1280]))+'\n')
 b.close()
