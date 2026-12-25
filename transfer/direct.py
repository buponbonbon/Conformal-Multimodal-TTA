from pathlib import Path
from urllib.request import urlopen
import re,json,concurrent.futures
urls=['https://arxiv.org/abs/1611.08832','https://arxiv.org/abs/2609.18622','https://arxiv.org/abs/2612.01729','https://raw.githubusercontent.com/scipopt/vipr/master/README.md','https://raw.githubusercontent.com/dvgyl/ranking-certificates/386eb7856e3dc6ec56f6ad7c7c36e6123d67bd72/README.md']
for doi in ['10.1007/s10288-012-0217-9','10.1016/j.orl.2008.08.003','10.1287/opre.1030.0065','10.1016/j.orl.2026.107586']:
 urls+=['https://api.crossref.org/works/'+doi,'https://link.springer.com/article/'+doi if doi.startswith('10.1007') else 'https://api.openalex.org/works/https://doi.org/'+doi]
def read(pair):
 i,url=pair
 try:
  raw=urlopen(url,timeout=20).read().decode()
  Path('/tmp/ref87-'+str(i)).write_text(raw)
  if 'api.crossref' in url:title=json.loads(raw)['message']['title'][0]
  elif 'api.openalex' in url:title=json.loads(raw)['title']
  elif 'github' in url:title=raw.strip().splitlines()[0]
  else:title=re.search('<title>(.*?)</title>',raw,re.S)[1].strip()
  return url+'\t'+' '.join(title.split())
 except Exception as e:return url+'\t'+str(e)
out=Path('results/E087')
out.mkdir()
with concurrent.futures.ThreadPoolExecutor(3) as pool:
 (out/'sources.tsv').write_text('\n'.join(pool.map(read,enumerate(urls)))+'\n')
