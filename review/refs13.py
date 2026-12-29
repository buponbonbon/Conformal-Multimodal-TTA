# RUN 433 Verify maximum feasible subsystem and Lagrangian references and check unresolved access.
import urllib.request,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
urls=['https://api.crossref.org/works/10.1007/s10107-002-0363-5','https://api.crossref.org/works/10.1287/mnsc.27.1.1','https://zenodo.org/api/records/23812960','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf','https://api.datacite.org/dois/10.5281/zenodo.23812960']
def fetch(url):
    try:
        b=urllib.request.urlopen(url,timeout=12).read()
        if b.startswith(b'%PDF'):return len(b)
        j=json.loads(b)
        m=j.get('message',j.get('data',{}).get('attributes',{}))
        return {k:m[k] for k in ['title','titles','page','volume','issue','author','published','descriptions','url'] if k in m}
    except Exception as e:return str(e)
with ThreadPoolExecutor(5) as pool:x=dict(zip(urls,pool.map(fetch,urls)))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(x,indent=2))
for k,v in x.items():print(k,str(v)[:115])
print('Checked five records. No priority claim.')
