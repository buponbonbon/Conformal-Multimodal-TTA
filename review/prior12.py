# RUN 424 Check source records for surrogate constraints and unresolved overlap risks.
import urllib.request,json,sys,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
urls=['https://api.crossref.org/works/10.1287/opre.23.3.434','https://api.crossref.org/works/10.1287/opre.13.6.879','https://api.crossref.org/works/10.1007/11811220_30','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf','https://zenodo.org/api/records/23812960','https://zenodo.org/records/23812960','https://api.datacite.org/dois/10.5281/zenodo.23812960','https://api.openalex.org/works/https://doi.org/10.1007/11811220_30','https://api.crossref.org/works/10.1007/s10107-020-01547-7']
def read(url):
    try:
        raw=urllib.request.urlopen(url,timeout=14).read()
        if raw.startswith(b'{'):
            x=json.loads(raw)
            y=x.get('message',x.get('data',{}).get('attributes',x))
            return {k:y[k] for k in ('title','titles','page','volume','issue','published','open_access','abstract','descriptions','author') if k in y}
        return dict(bytes=len(raw),sha=hashlib.sha256(raw).hexdigest())
    except Exception as e:return str(e)
with ThreadPoolExecutor(6) as p:res=dict(zip(urls,p.map(read,urls)))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(res,indent=2))
for k,v in res.items(): print(k,str(v)[:135])
print('Screened',len(res),'URLs. No assertion of priority.')
