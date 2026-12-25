import concurrent.futures,urllib.request as u,urllib.parse as p,json
from pathlib import Path
out=Path('results/E115');out.mkdir()
def get(q):
 url='https://api.crossref.org/journals/0957-4174/works?'+p.urlencode({'query.title':q,'rows':10,'select':'title,DOI,published'})
 try:
  a=json.load(u.urlopen(url,timeout=20))
  return [[q,' '.join(t['title'][0].split()),t['DOI']] for t in a['message']['items'] if t.get('title')]
 except Exception as e:return [[q,str(e)]]
with concurrent.futures.ThreadPoolExecutor(2) as pool,(out/'records.tsv').open('w') as f:
 for rows in pool.map(get,['classifier performance measures','classifier evaluation label noise','decision curve analysis','AUC robust classification','missing labels classifier evaluation','decision support system model evaluation']):
  for row in rows:print(*row,sep='\t',file=f,flush=True)
