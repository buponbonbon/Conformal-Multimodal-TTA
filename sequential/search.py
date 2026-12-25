import json,urllib.request as u,urllib.parse as p,concurrent.futures
from pathlib import Path
out=Path('results/E090')
out.mkdir()
queries=['adaptive testing model evaluation','active testing model selection','active AUC estimation','adaptive label acquisition model comparison','stochastic Boolean function evaluation','optimal decision trees symmetric Boolean functions','robust decision trees noisy queries','certified model ranking label errors','selective verification AUC','adaptive querying model ranking','AUROC certification label uncertainty','stochastic score classification']
def search(pair):
 q,db=pair
 url=('https://api.openalex.org/works?'+p.urlencode({'filter':'title.search:'+q,'select':'id,doi,title','per_page':8}) if db=='OA' else 'https://api.crossref.org/works?'+p.urlencode({'query.title':q,'rows':6,'select':'DOI,title'}))
 try:
  a=json.load(u.urlopen(url,timeout=15))
  rows=a['results'] if db=='OA' else a['message']['items']
  return [[q,db,' '.join((r['title'] if db=='OA' else r['title'][0]).split()),r.get('doi') or r.get('DOI') or r.get('id')] for r in rows] or [[q,db,'empty','']]
 except Exception as e:return [[q,db,str(e),'']]
with concurrent.futures.ThreadPoolExecutor(3) as pool,(out/'screen.tsv').open('w') as f:
 for rows in pool.map(search,[(q,db) for q in queries for db in ('OA','CR')]):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
