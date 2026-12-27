import re,json,urllib.request as u,subprocess
from pathlib import Path
a={}
for x in ['babbar25a','chaouki25a']:
 try:
    page=u.urlopen('https://proceedings.mlr.press/v267/'+x+'.html',timeout=15).read().decode()
    a[x]=re.findall(r'https?://[^"<> ]+?(?:\.pdf|github.com/[^"<> ]+)',page)[:8]
    pdf=next(v for v in a[x] if v.endswith('.pdf'))
    data=u.urlopen(pdf,timeout=25).read()
    text=subprocess.check_output(['pdftotext','-layout','-','-'],input=data).decode()
    Path('/tmp/'+x+'.txt').write_text(text)
    a[x].append(len(text))
 except Exception as e:a[x+'error']=str(e)
Path('results/E186/sources.json').write_text(json.dumps(a,indent=1)+'\n')
