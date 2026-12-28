# RUN 390 Concurrent primary source screening. Record access failures and section anchors.
import urllib.request as u,hashlib,json,sys,subprocess,re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
urls=['https://www.jmlr.org/papers/volume1/argamon-engelson00a/argamon-engelson00a.pdf','https://arxiv.org/pdf/cs/9811025','https://arxiv.org/pdf/2103.05331','https://www.nature.com/articles/s41598-024-58633-3.pdf','https://zenodo.org/api/records/23812960','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf','https://api.crossref.org/works/10.1145/130385.130417','https://aclanthology.org/J99-2004.pdf','https://aclanthology.org/J99-2005.pdf']
def get(url):
    try:
        b=u.urlopen(url,timeout=16).read()
        if b.startswith(b'%PDF'):
            s=subprocess.check_output(['pdftotext','-','-'],input=b).decode(errors='replace').split('\f')
            return url,hashlib.sha256(b).hexdigest(),' '.join(s[0].split())[:150],{k:[i+1 for i,t in enumerate(s) if k in ' '.join(t.lower().split())][:6] for k in ('vote entropy','test loss','query by committee')}
        j=json.loads(b)
        return url,j.get('message',j.get('metadata',{})).get('title')
    except Exception as e:return url,str(e)
with ThreadPoolExecutor(10) as pool:data=list(pool.map(get,urls))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(data,indent=2))
print('PDFs',sum(len(i)==4 for i in data),'of',len(data),'requests. HOLD priority')
