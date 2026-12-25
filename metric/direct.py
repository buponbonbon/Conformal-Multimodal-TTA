from pathlib import Path
import urllib.request as u,json,re,concurrent.futures
urls=['https://www.jmlr.org/papers/v15/waegeman14a.html','https://arxiv.org/abs/1310.4849','https://api.crossref.org/works/10.1093/mnrasl/slac120','https://proceedings.mlr.press/v108/fathony20a.html','https://arxiv.org/abs/1806.10051','https://api.openalex.org/works/https://doi.org/10.1093/mnrasl/slac120']
def run(t):
 i,url=t
 try:
  s=u.urlopen(url,timeout=16).read().decode()
  Path('/tmp/f96-'+str(i)).write_text(s)
  if 'api.' in url:
   x=json.loads(s);title=x['message']['title'][0] if 'crossref' in url else x['title']
  else:title=re.search('<title>(.*?)</title>',s,re.S|re.I)[1]
  return url+'\t'+' '.join(title.split())
 except Exception as e:return url+'\t'+str(e)
with concurrent.futures.ThreadPoolExecutor(3) as p:Path('results/E096/direct.tsv').write_text('\n'.join(p.map(run,enumerate(urls)))+'\n')
