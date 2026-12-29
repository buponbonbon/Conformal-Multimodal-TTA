# RUN 411 Verify closest AUC paper, decision certificates, ESWA exemplar and metadata. Record source failures.
import subprocess as sp,hashlib,json,urllib.request as u,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def fetch(url):
    try:
        b=u.urlopen(url,timeout=14).read()
        if b.startswith(b'%PDF'):
            t=sp.check_output(['pdftotext','-','-'],input=b).decode(errors='replace')
            Path('/tmp/ref'+url.split('/')[-1]+'.txt').write_text(t)
            return url,hashlib.sha256(b).hexdigest(),' '.join(t.split())[:190]
        if b.startswith(b'{'):
            j=json.loads(b);m=j.get('message',j.get('data',{}).get('attributes',{}))
            return url,m.get('title',m.get('titles')),m.get('page'),[x.get('family') for x in m.get('author',[])]
        return url,len(b)
    except Exception as e:return url,str(e)
urls=['https://arxiv.org/pdf/'+n for n in ('2612.01729','2504.18385','2609.18622')]+['https://api.crossref.org/works/'+n for n in ('10.1016/j.eswa.2023.122842','10.1038/s41467-022-28818-3','10.1007/s10994-024-06603-1','10.1007/11811220_30')]+['https://api.datacite.org/dois/10.5281/zenodo.23812960','https://zenodo.org/api/records/23812960','https://www.sciencedirect.com/journal/expert-systems-with-applications/publish/guide-for-authors','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf']
with ThreadPoolExecutor(10) as pool:data=list(pool.map(fetch,urls))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(data,indent=2))
print('Source screening',len(urls),'requests. No priority claim.')
