from pathlib import Path
import urllib.request as u,urllib.parse as p,json,time,concurrent.futures,re
qs=['Bayes optimality F measure maximizers','adversarial prediction multivariate measures','F measure optimization general algorithm','F1 score absence ground truth','F1 score label uncertainty','sharp bounds classification misclassification labels','classification partially identified performance','certified robustness evaluation label errors','imperfect gold standard classifier comparison','F measure comparison paired classifiers','adversarial F score','F measure noisy labels']
def read(q):
 try:
  url='https://api.crossref.org/works?'+p.urlencode({'query.title':q,'select':'title,DOI','rows':5})
  a=json.load(u.urlopen(url,timeout=14))
  return [[q,' '.join(r['title'][0].split()),r['DOI']] for r in a['message']['items'] if r.get('title')]
 except Exception as e:return [[q,str(e),'']]
with concurrent.futures.ThreadPoolExecutor(2) as pool,Path('results/E095/near.tsv').open('w') as f:
 for rows in pool.map(read,qs):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
