from pathlib import Path
import urllib.parse as p,urllib.request as u,json,concurrent.futures,sys
queries=['("F1 score" OR "F-measure") AND "partial verification" AND "bounds"','"F-beta" AND "classifier comparison"','"F-measure" AND "missing labels" AND "bounds"','"F1 score" AND "imperfect reference" AND "classifier comparison"','"verification bias" AND "paired ROC"','"AUROC" AND "model ranking" AND "label errors"','"classifier comparison" AND "label budget"','"F-measure" AND "adversarial prediction"']
def query(q):
 url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+p.urlencode(dict(query=q,format='json',pageSize=8))
 try:
  v=json.load(u.urlopen(url,timeout=14))
  return [[q,' '.join(a['title'].split()),a.get('doi') or a['id']] for a in v['resultList']['result']] or [[q,'empty']]
 except Exception as e:return [[q,str(e)]]
out=Path('results')/sys.argv[1]
out.mkdir()
with concurrent.futures.ThreadPoolExecutor(2) as pool,(out/'records.tsv').open('w') as f:
 for r in pool.map(query,queries):
  for row in r:print(*row,sep='\t',file=f)
