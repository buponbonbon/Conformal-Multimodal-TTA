import urllib.request as u,json,concurrent.futures as c,re
from pathlib import Path
ids=[x.split('\t')[3] for x in Path('results/E116/screen.tsv').read_text().splitlines()[1:11]]+['10.1038/s42256-024-00817-7','10.48550/arxiv.2609.18622','10.5281/zenodo.23812960']
def get(i):
 try:
  a=json.load(u.urlopen('https://api.openalex.org/works/https://doi.org/'+i,timeout=10))['abstract_inverted_index'] or {}
  s=' '.join(w for j,w in sorted((j,w) for w,v in a.items() for j in v))
  if s:Path('/tmp/'+i.split('/')[-1]).write_text(s)
  return [i,len(s),[w for w in ('audit','verif','auc','f1','f-beta','review','budget','certificate','benchmark','dataset') if w in s.lower()]]
 except Exception as e:return [i,str(e)]
with c.ThreadPoolExecutor(3) as pool:Path('results/E117/coverage.json').write_text(json.dumps(list(pool.map(get,ids)),indent=1)+'\n')
