from urllib.request import urlopen
import json,re
from pathlib import Path
def read(u):return urlopen(u,timeout=10).read().decode()
links=['https://proceedings.mlr.press/v119/','https://ojs.aaai.org/index.php/AAAI/article/view/5711','https://github.com/iachas/nih-chest-xray-labels']+['https://pypi.org/pypi/'+k+'/json' for k in ['pystreed','gosdt','pydl8.5']]
a={}
for u in links:
 try:
    s=read(u)
    if 'pypi' in u:a[u]=json.loads(s)['info']['version']
    elif 'mlr' in u:
        i=s.lower().index('generalized and scalable optimal sparse decision trees')
        a[u]=s[i-60:i+580]
    elif 'aaai' in u:a[u]=re.findall(r'<meta name="citation_[^>]+>',s)[:12]
    else:a[u]=list(set(re.findall(r'[a-zA-Z0-9_-]+\.csv',s)))[:25]
 except Exception as e:a[u]=str(e)
Path('results/E163/sources.json').write_text(json.dumps(a,indent=2)+'\n')
