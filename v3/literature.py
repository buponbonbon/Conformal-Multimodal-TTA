# RUN 272 Parallel Crossref, PMLR and arXiv metadata, six overlap works.
# RUN 273 Read public full texts, extract evidence by section. Keep only metadata in Git.
import sys,json,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
k=sys.argv[1]
out=Path('results/E'+k)
doi=['10.1007/11811220_30','10.1007/s10107-002-0363-5','10.1609/aaai.v35i5.16494','10.1287/opre.2019.1889']
if k=='272':
    urls=['https://api.crossref.org/works/'+x for x in doi]+['https://proceedings.mlr.press/v139/kossen21a.bib','https://arxiv.org/abs/2609.18622']
else:
    urls=['https://link.springer.com/content/pdf/'+x+'.pdf' for x in doi[:2]]+['https://ojs.aaai.org/index.php/AAAI/article/download/16494/16301','https://arxiv.org/pdf/1606.01530','https://proceedings.mlr.press/v139/kossen21a/kossen21a.pdf','https://arxiv.org/pdf/2609.18622']
def task(p):
    i,url=p
    try:
        raw=urlopen(url,timeout=18).read()
        if k=='272':
            if i<4:
                obj=json.loads(raw)['message']
                return {a:obj.get(a) for a in ['title','author','DOI','page','published','container-title']}
            return raw.decode().split('<title>')[-1].split('</title>')[0][:500]
        txt=subprocess.check_output(['pdftotext','-','-'],input=raw,stderr=subprocess.DEVNULL)
        Path('/tmp/work'+str(i)+'.txt').write_bytes(txt)
        return [url,hashlib.sha256(raw).hexdigest(),len(txt),' '.join(txt.decode().split())[:130]]
    except Exception as e:return {'error':str(e)}
with ThreadPoolExecutor(6) as pool:res=list(pool.map(task,enumerate(urls)))
(out/'records.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
print('Available',sum('error' not in x for x in res),'of 6. Review identity manually')
