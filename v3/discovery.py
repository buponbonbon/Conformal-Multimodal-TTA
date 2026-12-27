# RUN 273c Seek public repository full texts by DOI for two unresolved references.
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import json,re,subprocess,hashlib
from pathlib import Path
dois=['10.1007/11811220_30','10.1007/s10107-002-0363-5']
urls=[t+x for t in ['https://api.openalex.org/works/https://doi.org/','https://api.semanticscholar.org/graph/v1/paper/DOI:'] for x in dois]
urls=[x+'?fields=title,openAccessPdf' if 'semanticscholar' in x else x for x in urls]
urls+=['https://research.nii.ac.jp/~uno/papers.htm','https://research.nii.ac.jp/~uno/works.htm','https://research.nii.ac.jp/~uno/','https://www.ming.mw.tum.de/en/optal/team/marc-pfetsch/','https://www2.mathematik.tu-darmstadt.de/~pfetsch/publications.html','https://www2.mathematik.tu-darmstadt.de/~pfetsch/']
def work(url):
    try:
        raw=urlopen(url,timeout=12).read().decode(errors='ignore')
        if 'api.' in url:
            data=json.loads(raw)
            links=[x.get('pdf_url') or x.get('landing_page_url') for x in data.get('locations',[])]
            return [url,data.get('title'),links,data.get('openAccessPdf')]
        raw=' '.join(raw.split())
        return [url,[raw[max(0,m.start()-180):m.end()+240] for m in re.finditer('minimal explanations|feasible subsystem|publications|papers.htm',raw,re.I)][:6]]
    except Exception as e:return [url,str(e)]
with ThreadPoolExecutor(5) as pool:
    res=list(pool.map(work,urls))
Path('results/E273c/links.json').write_text(json.dumps(res,indent=1))
print('Public repository lookup',len(res),'responses including retrieval errors')
