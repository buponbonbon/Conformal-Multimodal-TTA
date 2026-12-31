# RUN 485 Inspect specific nearest records, PMLB citation and crowd data fields.
import sys,json,urllib.request as u,urllib.parse as p,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
urls=['https://api.crossref.org/works/10.1186/s13040-017-0154-4','https://raw.githubusercontent.com/Toloka/crowd-kit/main/crowdkit/datasets/_loaders.py','https://arxiv.org/pdf/2612.13138','https://api.crossref.org/works/10.1007/s41060-026-01363-8','https://zenodo.org/records/25134587','https://raw.githubusercontent.com/EpistasisLab/pmlb/master/README.md','https://raw.githubusercontent.com/cleanlab/active-learning-examples/main/README.md']
def get(url):
    try:
        b=u.urlopen(url,timeout=20).read()
        if b.startswith(b'%PDF'):s=subprocess.check_output(['pdftotext','-','-'],input=b).decode()
        else:s=b.decode(errors='replace')
        Path('/tmp/close21_'+str(urls.index(url))).write_text(s)
        info=[(x['title'],x.get('doi')) for x in json.loads(s)['results']] if 'openalex' in url else len(b)
        return [hashlib.sha256(b).hexdigest(),info]
    except Exception as ex:return str(ex)
with ThreadPoolExecutor(6) as pool:r=list(pool.map(get,urls))
Path('results/E'+sys.argv[1]+'/search.json').write_text(json.dumps(dict(zip(urls,r)),indent=2))
for i,z in enumerate(r):print(i,str(z)[:130].strip())
print('Screened',len(urls),'sources or queries, accessible',sum(isinstance(x,list) for x in r))
