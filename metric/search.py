from pathlib import Path
import urllib.request as u,urllib.parse as p,json,time,concurrent.futures,re
qs=['F1 score label noise bounds','F-measure incomplete labels','F1 score partial ground truth','F1 robustness label errors','confusion matrix adversarial label flips','robust classifier comparison imperfect reference','F-measure adversarial prediction','F1 score confidence bounds','F-score evaluation missing labels','robust performance metrics noisy labels','linear fractional performance measures classification','certified model ranking F1']
def read(q):
 try:
  url='https://api.crossref.org/works?'+p.urlencode({'query.title':q,'select':'title,DOI','rows':5})
  a=json.load(u.urlopen(url,timeout=14))
  return [[q,' '.join(r['title'][0].split()),r['DOI']] for r in a['message']['items'] if r.get('title')]
 except Exception as e:return [[q,str(e),'']]
with concurrent.futures.ThreadPoolExecutor(2) as pool,Path('results/E094/near.tsv').open('w') as f:
 for rows in pool.map(read,qs):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
