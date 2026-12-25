import json,urllib.request as u,concurrent.futures
from pathlib import Path
def check(d):
 try:
  a=json.load(u.urlopen('https://api.crossref.org/works/10.1016/j.eswa.'+d,timeout=14))['message']
  return dict(code=d,title=a['title'][0],doi=a['DOI'],journal=a['container-title'][0],year=a['published']['date-parts'][0][0],volume=a['volume'],pages=a.get('page'),names=[[x['given'],x['family']] for x in a['author']],abstract=bool(a.get('abstract')))
 except Exception as e:return dict(code=d,error=str(e))
with concurrent.futures.ThreadPoolExecutor(3) as p:Path('results/E115/details.json').write_text(json.dumps(list(p.map(check,['2017.09.045','2016.09.003','2023.119564'])),indent=2)+'\n')
