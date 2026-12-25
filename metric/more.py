from pathlib import Path
import json,urllib.parse as p,urllib.request as u,concurrent.futures
qs=['F-measure','F-beta score','classifier dominance','F-score comparison','robust model comparison','harmonic mean inequality','multiple performance metrics','F1 score estimation','F measure maximization','active testing model selection','classifier evaluation incomplete labels']
def read(q):
 try:
  url='https://api.openalex.org/works?'+p.urlencode({'filter':'title.search:'+q,'select':'id,title,doi','per_page':12})
  R=json.load(u.urlopen(url,timeout=15))['results']
  return [[q,' '.join((r['title'] or '').split()),r['doi'] or r['id']] for r in R] or [[q,'empty']]
 except Exception as e:return [[q,str(e)]]
with concurrent.futures.ThreadPoolExecutor(2) as pool,Path('results/E104/titles.tsv').open('w') as f:
 for rows in pool.map(read,qs):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
