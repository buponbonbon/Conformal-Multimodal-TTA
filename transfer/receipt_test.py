from receipt import verify,require
from playwright.sync_api import sync_playwright
from pathlib import Path
from copy import deepcopy
import json,random
out=Path('results/E089')
out.mkdir()
rng=random.Random(8901)
stats={'accepted':0,'rejected':0,'positive':0,'negative':0}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page()
 p.set_content(Path('transfer/Frontier.html').read_text())
 for i in range(20):
  n=60+i
  y=[rng.randrange(2) for _ in range(n)]
  x=dict(y=y,B=[v+rng.random() for v in y],A=[rng.random() for _ in y],C=[rng.random() for _ in y])
  if i%2:x['A']=x['B']
  p.set_input_files('#file',dict(name='x.json',mimeType='application/json',buffer=json.dumps(x).encode()))
  p.click('#go')
  with p.expect_download() as e:p.click('#save')
  r=json.loads(e.value.path().read_text())
  verify(x,r)
  stats['accepted']+=1
  if i==0:
   for key,v in [('input',x),('receipt',r)]:(out/(key+'.json')).write_text(json.dumps(v)+'\n')
  for row in r['rows']:
   stats['positive']+=row['status']=='feasible'
   stats['negative']+=row['status']=='excluded'
  for j in range(4):
   q=deepcopy(r)
   if j==0:q['rows'].pop()
   if j==1:q['rows'][0]['bp']=1
   if j==2:q['firstExcludedCaps'][0][0]+=1
   if j==3:
    row=q['rows'][5]
    if row['status']=='feasible':row.update(status='excluded',plan=None,cases=[],trace=[])
    else:row.update(status='feasible',plan=n,cases=list(range(1,n+1)))
   try:verify(x,q)
   except (ValueError,AssertionError):stats['rejected']+=1
   else:raise RuntimeError((i,j))
 b.close()
print(stats)
(out/'summary.json').write_text(json.dumps(stats)+'\n')
