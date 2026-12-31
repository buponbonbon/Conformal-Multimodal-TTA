# RUN 456 Review safe improvement and active label benchmarks, verify bibliographic metadata and assess access.
import urllib.request as u,hashlib,json,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
urls=['https://arxiv.org/pdf/1712.06924','https://arxiv.org/pdf/2301.11856','https://proceedings.mlr.press/v97/laroche19a.html','https://zenodo.org/api/records/23812960','https://api.crossref.org/works/10.1023/A:1008291730081','https://api.crossref.org/works?query.title=Rollout%20Algorithms%20for%20Combinatorial%20Optimization&rows=2','https://api.openalex.org/works?search=safe%20policy%20improvement%20label%20acquisition%20verification&per-page=6','https://docs.cleanlab.ai/v2.7.1/cleanlab/multiannotator.html']
def get(link):
    try:
        b=u.urlopen(link,timeout=15).read()
        if b.startswith(b'%PDF'):
            s=subprocess.check_output(['pdftotext','-','-'],input=b).decode()
            Path('/tmp/prior18'+link.split('/')[-1]).write_text(s)
            return [hashlib.sha256(b).hexdigest(),' '.join(s.split())[:140]]
        if b.startswith(b'{'):
            j=json.loads(b);m=j.get('message',j)
            return [{k:z.get(k) for k in ['title','DOI','doi','volume','page','issued']} for z in m.get('items',m.get('results',[m]))]
        Path('/tmp/'+link.split('/')[-1]).write_bytes(b)
        return len(b)
    except Exception as e:return str(e)
with ThreadPoolExecutor(6) as pool:d=dict(zip(urls,pool.map(get,urls)))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(d,indent=2))
for k,v in d.items():print(k,str(v)[:145].strip())
print('Screened',len(d),'links. No first-priority claim.')
