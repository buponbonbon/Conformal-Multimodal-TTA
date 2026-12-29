# RUN 433b Verify full-text provenance and inspect the DOI landing record for the closest comparison.
import urllib.request as u,json,hashlib,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
def inspect(url):
    try:
        b=u.urlopen(url,timeout=14).read()
        if b.startswith(b'%PDF'):
            t=subprocess.check_output(['pdftotext','-','-'],input=b)
            return [hashlib.sha256(b).hexdigest(),t.count(b'\x0c'),b'Theorem 9' in t]
        if b.startswith(b'{'):
            m=json.loads(b)['data']['attributes']
            return [m.get('creators'),m.get('relatedIdentifiers'),m.get('contentUrl')]
        return len(b)
    except Exception as e:return str(e)
urls=['https://doi.org/10.5281/zenodo.23812960','https://zenodo.org/doi/10.5281/zenodo.23812960','https://zenodo.org/records/23812960','https://api.datacite.org/dois/10.5281/zenodo.23812960','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf']
with ThreadPoolExecutor(5) as p:res=dict(zip(urls,p.map(inspect,urls)))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(res,indent=2))
print('DOI and chapter access checked',res[urls[-1]])
