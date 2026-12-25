from pathlib import Path
import json,urllib.request as u,concurrent.futures,re
urls=['https://proceedings.mlr.press/v139/kossen21a.html','https://api.crossref.org/works/10.1007/978-3-031-18367-6_10','https://api.openalex.org/works/https://doi.org/10.1007/978-3-031-18367-6_10','https://link.springer.com/chapter/10.1007/978-3-031-18367-6_10','https://api.openalex.org/works/https://doi.org/10.1016/j.orl.2026.107586','https://api.openalex.org/works?filter=title.search:adaptivity%20gaps%20stochastic%20boolean&per_page=3','https://api.openalex.org/works?filter=title.search:budgeted%20boolean%20function%20evaluation&per_page=5']
def get(t):
 i,url=t
 try:
  s=u.urlopen(url,timeout=18).read().decode()
  Path('/tmp/p93-'+str(i)).write_text(s)
  if 'api.' in url:
   a=json.loads(s)
   if 'results' in a:return url+'\t'+str([(r['title'],r['doi']) for r in a['results']])
   title=a['message']['title'][0] if 'crossref' in url else a['title']
  else:title=re.search('<title>(.*?)</title>',s,re.S)[1]
  return url+'\t'+' '.join(title.split())
 except Exception as e:return url+'\t'+str(e)
with concurrent.futures.ThreadPoolExecutor(3) as p:Path('results/E093/direct.tsv').write_text('\n'.join(p.map(get,enumerate(urls)))+'\n')
