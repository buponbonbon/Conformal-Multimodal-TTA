import urllib.request as u,urllib.parse as p,json,concurrent.futures,sys
from pathlib import Path
out=Path('results')/sys.argv[1];out.mkdir()
urls=['https://api.crossref.org/works/'+x for x in ['10.2140/pjm.1965.15.835','10.1002/bimj.201800240','10.1093/mnrasl/slac120','10.1007/978-3-319-59250-3_13']]
for q in ['decision curve analysis','net benefit','decision curves','decision curve']:
 urls.append('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+p.urlencode(dict(query='TITLE_ABS:"'+q+'" AND (TITLE_ABS:"misclassification" OR TITLE_ABS:"verification bias" OR TITLE_ABS:"incomplete verification" OR TITLE_ABS:"reference standard bias" OR TITLE_ABS:"imperfect gold standard")',format='json',pageSize=20)))
def get(t):
 i,url=t
 try:
  s=json.load(u.urlopen(url,timeout=18))
  if i<4:
   a=s['message']
   print(i,a.get('title'),a.get('volume'),a.get('page'),[x.get('family') for x in a['author']],flush=True)
   return [[url,a['title'][0],a['DOI']]]
  return [[str(i),r['title'],r.get('doi') or r.get('id')] for r in s['resultList']['result']] or [[str(i),'empty']]
 except Exception as e:return [[url,str(e)]]
with concurrent.futures.ThreadPoolExecutor(3) as p,(out/'records.tsv').open('w') as f:
 for rows in p.map(get,enumerate(urls)):
  for row in rows:print(*row,sep='\t',file=f)
