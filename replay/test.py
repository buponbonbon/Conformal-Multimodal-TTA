from playwright.sync_api import sync_playwright
from pathlib import Path
import json,time,sys
out=Path('results')/sys.argv[1]
out.mkdir()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page()
 page.goto(Path('replay/index.html').resolve().as_uri())
 page.set_input_files('#data',list(Path('/tmp/cxr34').glob('rsna*.csv')))
 for case in ['valid','gap','cap','split','weight','corner','wrongfile']:
  proof=json.loads(Path('results/E075/certificate.json').read_text())
  if case=='gap':proof.pop(1)
  if case=='cap':proof[1]['r']+=1
  if case=='split':proof[0]['tree']=[1]
  if case=='weight':proof[0]['tree']=10001
  if case=='corner':proof[-1]['tree']=0
  if case=='wrongfile':page.set_input_files('#data',[dict(name='rsna_labels.csv',mimeType='text/csv',buffer=b'x')])
  if case!='valid':page.set_input_files('#proof',dict(name='test.json',mimeType='application/json',buffer=json.dumps(proof).encode()))
  start=time.monotonic()
  page.click('#run')
  page.wait_for_function('!document.querySelector("#run").disabled',timeout=180000)
  msg=page.inner_text('#result')
  print(case,msg,flush=True)
  (out/(case+'.txt')).write_text(b.version+' '+str(time.monotonic()-start)+'\n'+msg+'\n')
  assert ('309 leaves' in msg and '798350,128611' in msg and '124644750,-892030' in msg) if case=='valid' else msg.startswith('Unverified')
