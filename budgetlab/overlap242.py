import json,urllib.parse as p,urllib.request as u,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
queries=["maximum feasible subsystem conflict hypergraph IIS cover inequalities","proof logging pseudo boolean optimization certifying integer programming","AUROC partial labels missing verification bounds rank uncertainty","auditing model selection label certificates multiple classifiers","certificates for maximum feasible subsystem infeasible subsets"]
def lookup(x):
    db,q=x
    url=('https://api.openalex.org/works?'+p.urlencode({'search':q,'per_page':8,'select':'title,doi'}) if db=='oa' else 'https://api.crossref.org/works?'+p.urlencode({'query.bibliographic':q,'rows':8,'select':'title,DOI'}))
    try:
        data=json.load(u.urlopen(url,timeout=15))
        return data['results'] if db=='oa' else data['message']['items']
    except Exception as e:return str(e)
jobs=[(db,q) for db in ('oa','cr') for q in queries]
with ThreadPoolExecutor(3) as pool:
    Path('results/E'+sys.argv[1]+'/prior.json').write_text(json.dumps({str(k):v for k,v in zip(jobs,pool.map(lookup,jobs))},indent=1)+'\n')
