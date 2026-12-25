import urllib.request as u, urllib.parse as p, json, concurrent.futures as cf,sys,csv
from pathlib import Path
dest=Path('results')/('E'+sys.argv[1] if len(sys.argv)>1 else 'E116')
queries=['label noise','noisy labels','mislabel detection','classifier performance evaluation','robustness certification','classifier comparison','AUC optimization','uncertainty estimation','*minimum label verification AUROC F score','*certifying classifier comparison test label errors']
def lookup(q):
 url='https://api.crossref.org/'+('' if q.startswith('*') else 'journals/0925-2312/')+'works?'+p.urlencode({'query.title':q.strip('*'),'filter':'from-pub-date:2024-01-01,until-pub-date:2026-12-25','rows':20,'select':'DOI,title,published,container-title'})
 try:
  return [[q,x['DOI'],x['published']['date-parts'][0][0],x['container-title'][0],x['title'][0]] for x in json.load(u.urlopen(url,timeout=20))['message']['items'] if x.get('title') and x.get('container-title')]
 except Exception as e:return [[q,'error',str(e)]]
with cf.ThreadPoolExecutor(2) as pool, (dest/'hits.tsv').open('w') as f:
 for rows in pool.map(lookup,queries):
  csv.writer(f,delimiter='\t',lineterminator='\n').writerows(rows)
  print(rows[0][:3] if rows else 'empty',flush=True)
