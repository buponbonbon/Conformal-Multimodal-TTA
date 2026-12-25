import urllib.parse as p,urllib.request as u,concurrent.futures,json,re,sys
from pathlib import Path
out=Path('results')/sys.argv[1];out.mkdir()
urls=['https://www.sciencedirect.com/journal/expert-systems-with-applications/about/insights','https://www.sciencedirect.com/journal/expert-systems-with-applications/about/aims-and-scope','https://www.sciencedirect.com/journal/expert-systems-with-applications/publish/guide-for-authors','https://www.jmlr.org/papers/v15/waegeman14a.html','https://proceedings.mlr.press/v108/fathony20a.html','https://api.crossref.org/works/10.1007/s10288-012-0217-9']
Q=['decision curve analysis missing outcomes','net benefit decision curves verification bias','decision curve analysis label noise','robust decision curve analysis misclassification','partial identification net benefit decision curves','simultaneous inference decision curves','interval multicover points demands','active testing classifier comparison','decision curve analysis imperfect reference standard','decision curve analysis sensitivity analysis']
def get(i):
 url=urls[i]
 try:
  s=u.urlopen(url,timeout=16).read().decode()
  Path('/tmp/eswa'+str(i)).write_text(s)
  title=json.loads(s)['message']['title'][0] if 'crossref' in url else re.search('<title[^>]*>(.*?)</title>',s,re.S|re.I)[1]
  return [url,' '.join(title.split())]
 except Exception as e:return [url,str(e)]
def search(z):
 q,db=z
 if db=='EuropePMC':url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+p.urlencode(dict(query='TITLE_ABS:"decision curve" AND TITLE_ABS:"'+q+'"',format='json',pageSize=8))
 elif db=='OpenAlex':url='https://api.openalex.org/works?'+p.urlencode({'filter':'title.search:'+q,'select':'id,title,doi','per_page':8})
 else:url='https://api.crossref.org/works?'+p.urlencode({'query.title':q,'rows':6,'select':'DOI,title'})
 try:
  obj=json.load(u.urlopen(url,timeout=15))
  rows=obj['resultList']['result'] if db=='EuropePMC' else obj['results'] if db=='OpenAlex' else obj['message']['items']
  return [[q,db,' '.join((a['title'][0] if db=='Crossref' else a['title']).split()),a.get('doi') or a.get('DOI') or a.get('id')] for a in rows if a.get('title')] or [[q,db,'empty']]
 except Exception as e:return [[q,db,str(e)]]
with concurrent.futures.ThreadPoolExecutor(4) as pool,(out/'screen.tsv').open('w') as f:
 for r in pool.map(get,range(len(urls))):print(*r,sep='\t',file=f,flush=True)
 for rows in pool.map(search,[(q,d) for d in ('Crossref','OpenAlex') for q in Q]+[(q,'EuropePMC') for q in ['missing outcomes','verification bias','partial identification','simultaneous confidence bands','label noise','imperfect reference standard']]):
  for r in rows:print(*r,sep='\t',file=f,flush=True)
