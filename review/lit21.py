# RUN 483 Check accessible field-price schemas and novelty overlap, retain failed queries.
import sys,json,urllib.request as u,urllib.parse as p,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
urls=['https://raw.githubusercontent.com/Toloka/crowd-kit/main/crowdkit/datasets/load_dataset.py','https://raw.githubusercontent.com/cleanlab/cleanlab/master/cleanlab/multiannotator.py','https://www.prolific.com/pricing','https://zenodo.org/api/records/23812960','https://arxiv.org/pdf/2301.11856','https://proceedings.mlr.press/v97/laroche19a.html','https://api.crossref.org/works/10.1023/a:1009635226865']+['https://api.openalex.org/works?search='+p.quote(t)+'&per_page=6' for t in ['AUROC partially labelled data verification bias bounds','active learning relabeling costs annotation cost datasets','budgeted label acquisition verification robust AUC']]
def get(url):
    try:
        b=u.urlopen(url,timeout=20).read()
        if b.startswith(b'%PDF'):s=subprocess.check_output(['pdftotext','-','-'],input=b).decode()
        else:s=b.decode(errors='replace')
        Path('/tmp/read21_'+str(urls.index(url))).write_text(s)
        info=[(x['title'],x.get('doi')) for x in json.loads(s)['results']] if 'openalex' in url else len(b)
        return [hashlib.sha256(b).hexdigest(),info]
    except Exception as ex:return str(ex)
with ThreadPoolExecutor(6) as pool:r=list(pool.map(get,urls))
Path('results/E'+sys.argv[1]+'/search.json').write_text(json.dumps(dict(zip(urls,r)),indent=2))
for i,z in enumerate(r):print(i,str(z)[:130].strip())
print('Screened',len(urls),'sources or queries, accessible',sum(isinstance(x,list) for x in r))
