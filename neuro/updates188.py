import sys,json,csv,time,re,html
from urllib.request import urlopen
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,'paper')
from check_doi import entries,normalize
def query(r):
 d=r['DOI']
 time.sleep(.45)
 try:
    if d.startswith(('10.48550','10.5281')):
        a=json.load(urlopen('https://api.datacite.org/dois/'+d,timeout=7))['data']['attributes']
        return [r['key'],d,any(normalize(r['title'])==normalize(t['title']) for t in a['titles']),a.get('relatedIdentifiers',[])]
    a=json.load(urlopen('https://api.crossref.org/works/'+quote(d,safe='/'),timeout=7))['message']
    title=a['title'][0]
    return [r['key'],d,normalize(r['title']) in [normalize(title),normalize(title+' '+' '.join(a.get('subtitle',[])))],{k:a[k] for k in ('update-to','updated-by','relation') if a.get(k)}]
 except Exception as e:return [r['key'],d,str(e),None]
out=Path('results/E188')
try:
 s=urlopen('https://link.springer.com/journal/10489/submission-guidelines',timeout=9).read().decode()
 (out/'guide.txt').write_text('\n'.join(html.unescape(re.sub('<[^>]+>',' ',l)).strip()[:300] for l in s.splitlines() if re.search('blind|abstract|keywords|peer review|word limit',l,re.I))[:4000].strip()+'\n')
except Exception as e:(out/'guide.txt').write_text(str(e)+'\n')
with ThreadPoolExecutor(3) as pool,(out/'current.jsonl').open('w') as f:
 for row in pool.map(query,[r for r in entries() if r['DOI']]):f.write(json.dumps(row)+'\n');f.flush()
