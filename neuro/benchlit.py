import urllib.request as u, urllib.parse as p,json,concurrent.futures as cf
from pathlib import Path
qs=['Adaptive Submodular Ranking and Routing','Near-Optimal Bayesian Active Learning with Noisy Observations','Optimal Decision Trees via Dynamic Programming','Stochastic Function Certification with Correlations','Adaptivity Gaps for the Stochastic Boolean Function Evaluation Problem','Optimal decision tree learning for boolean functions','Decision Region Determination','Stochastic score classification unit cost nonadaptive optimal threshold','simple games desirability ordering threshold functions']
def fetch(q):
 try:
    url='https://api.openalex.org/works?'+p.urlencode({'search':q,'per_page':6,'select':'title,doi,publication_year,open_access'})
    return json.load(u.urlopen(url,timeout=14))['results']
 except Exception as e:return str(e)
with cf.ThreadPoolExecutor(3) as pool:
 Path('results/E151/metadata.json').write_text(json.dumps(dict(zip(qs,pool.map(fetch,qs))),indent=2)+'\n')
