from pathlib import Path
import urllib.request as u,urllib.parse as p,json,time,concurrent.futures,re
qs=['adaptivity gap stochastic boolean function evaluation','adaptive stochastic score classification','subcube partitions decision trees','adaptive testing budgeted classification','stochastic function evaluation limited budget','adaptive probing boolean function','sequential model selection active testing','decision dependent information discovery robust cardinality','verification bias AUC adaptive sampling','AUROC model comparison adaptive labels','adaptive query certificate complexity','stochastic knapsack adaptivity gap']
def read(q):
 try:
  url='https://api.crossref.org/works?'+p.urlencode({'query.title':q,'select':'title,DOI','rows':5})
  a=json.load(u.urlopen(url,timeout=14))
  return [[q,' '.join(r['title'][0].split()),r['DOI']] for r in a['message']['items'] if r.get('title')]
 except Exception as e:return [[q,str(e),'']]
with concurrent.futures.ThreadPoolExecutor(2) as pool,Path('results/E092/near.tsv').open('w') as f:
 for rows in pool.map(read,qs):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
