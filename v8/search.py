# RUN 381 Concurrent bibliographic overlap screening by theme and full text checks.
import urllib.request as u,urllib.parse as q,json,sys,hashlib,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
queries=['active testing model evaluation labels','active label cleaning acquisition relabeling','adaptive submodularity noisy tests decision regions','optimal decision trees noisy test selection','AUC bounds label noise robustness','active model comparison area ROC']
urls=['https://api.crossref.org/works?rows=5&query.bibliographic='+q.quote(t) for t in queries]+['https://arxiv.org/pdf/'+x for x in ['1003.3967','1010.3091','2301.11856','2103.05331']]+['https://zenodo.org/api/records/23812960','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf']
def get(url):
    try:
        b=u.urlopen(url,timeout=20).read()
        if b.startswith(b'%PDF'):
            s=' '.join(subprocess.check_output(['pdftotext','-','-'],input=b).decode(errors='replace').split())
            return url,hashlib.sha256(b).hexdigest(),s[:240],{x:s.lower().count(x) for x in ['auroc','label noise','adaptive','verification']}
        j=json.loads(b)
        if 'metadata' in j:return url,j['metadata']['title']
        return url,[(x.get('title'),x.get('DOI')) for x in j['message']['items']]
    except Exception as e:return url,str(e)[:140]
with ThreadPoolExecutor(12) as pool:r=list(pool.map(get,urls))
Path('results/E'+sys.argv[1]+'/sources.json').write_text(json.dumps(r,indent=2))
print('Screened',len(r),'requests, PDF extracts',sum(len(x)==4 for x in r),'HOLD priority')
