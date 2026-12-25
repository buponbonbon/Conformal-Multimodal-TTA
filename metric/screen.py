from pathlib import Path
import urllib.request as u,urllib.parse as p,json,time,concurrent.futures,re
qs=['F beta score curves classifier comparison','F measure dominance classifiers','robust F measure uncertain labels','F score bounds partial verification','simultaneous inference precision recall curves','F measure confidence bands','partial identification classifier evaluation','paired F1 score comparison','robust F beta optimization','joint optimization AUC F1 score','certificates missing test labels','robust evaluation performance metrics']
def read(q):
 try:
  url='https://api.crossref.org/works?'+p.urlencode({'query.title':q,'select':'title,DOI','rows':5})
  a=json.load(u.urlopen(url,timeout=14))
  return [[q,' '.join(r['title'][0].split()),r['DOI']] for r in a['message']['items'] if r.get('title')]
 except Exception as e:return [[q,str(e),'']]
with concurrent.futures.ThreadPoolExecutor(2) as pool,Path('results/E098/near.tsv').open('w') as f:
 for rows in pool.map(read,qs):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
