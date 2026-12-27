import re,json,urllib.request as u,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
names=re.findall(r'v267/([a-z]+25[a-z]+).html',Path('results/E184/links.json').read_text())[:2]
def fetch(x):
 pdf='https://proceedings.mlr.press/v267/'+x+'/'+x+'.pdf' if x!='jia' else 'https://www.jmlr.org/papers/volume25/23-1484/23-1484.pdf'
 try:
    data=u.urlopen(pdf,timeout=22).read()
    text=subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode()
    Path('/tmp/'+x+'.txt').write_text(text)
    return [pdf,len(text),re.findall(r'https://github.com/[\S]+',text)[:4]]
 except Exception as e:return str(e)
with ThreadPoolExecutor(3) as p:Path('results/E185/fulltext.json').write_text(json.dumps(list(p.map(fetch,names+['jia'])),indent=2)+'\n')
