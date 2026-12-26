import urllib.request as u,urllib.parse as p,json,concurrent.futures as cf,subprocess
from pathlib import Path
qs=['Adaptive Submodular Ranking and Routing','Near-Optimal Bayesian Active Learning with Noisy Observations','Optimal binary decision trees','Adaptive greedy algorithm for decision region determination','A decision theoretic generalization of on-line learning and an application to boosting','Induction of decision trees']
def fetch(q):
 try:
    if q.startswith('http'):
        path='/tmp/g-'+q.split('/')[-1]
        Path(path+'.pdf').write_bytes(u.urlopen(q,timeout=18).read())
        subprocess.run(['pdftotext','-layout',path+'.pdf',path],check=True,stderr=subprocess.DEVNULL)
        return Path(path).read_text()[:140].strip()
    url='https://api.crossref.org/works?'+p.urlencode({'query.title':q,'rows':3,'select':'DOI,title,author,published,container-title,page,volume'})
    return json.load(u.urlopen(url,timeout=14))['message']['items']
 except Exception as e:return str(e)
qs+=['https://arxiv.org/pdf/'+x for x in ['1010.3091','2111.05687','2208.03810','2604.02611','1606.01530','0809.0519']]
with cf.ThreadPoolExecutor(3) as pool:
 Path('results/E152/records.json').write_text(json.dumps(dict(zip(qs,pool.map(fetch,qs))),indent=2)+'\n')
