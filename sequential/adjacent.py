import urllib.request as u,concurrent.futures, json,re
from pathlib import Path
urls=['https://proceedings.mlr.press/v130/kossen21a.html','https://arxiv.org/abs/2609.18622','https://arxiv.org/abs/1106.4028','https://arxiv.org/abs/1303.0726','https://arxiv.org/abs/1806.10672','https://arxiv.org/abs/1003.3967']
for d in ['10.1287/opre.2023.0431','10.1007/s00453-022-00982-4','10.1016/j.orl.2026.107586','10.1007/s10288-012-0217-9']:
 urls.append('https://api.crossref.org/works/'+d)
def get(t):
 i,url=t
 try:
  s=u.urlopen(url,timeout=16).read().decode()
  Path('/tmp/seq'+str(i)).write_text(s)
  title=json.loads(s)['message']['title'][0] if 'crossref' in url else re.search('<title>(.*?)</title>',s,re.S)[1]
  return url+'\t'+' '.join(title.split())
 except Exception as e:return url+'\t'+str(e)
with concurrent.futures.ThreadPoolExecutor(3) as p:Path('results/E091/direct.tsv').write_text('\n'.join(p.map(get,enumerate(urls)))+'\n')
