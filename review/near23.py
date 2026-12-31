# RUN 499 Screen nearest prior literature on instance optimality and certificate complexity.
import urllib.request as u,urllib.parse as p,json,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
terms=['instance complexity decision trees certificate complexity Grossman','instance optimality decision trees Boolean functions competitive ratio','adaptive query strategies competitive analysis certificate cost boolean functions','robust AUROC label acquisition certificate budget decision tree','instance optimality decision trees and beyond']
def get(t):
    try:
        x=json.load(u.urlopen('https://api.openalex.org/works?search='+p.quote(t)+'&per_page=12',timeout=20))
        return [[a['title'],a['doi'],a['publication_year'],[b['author']['display_name'] for b in a['authorships'][:6]]] for a in x['results']]
    except Exception as exc:return str(exc)
with ThreadPoolExecutor(5) as pool:r=dict(zip(terms,pool.map(get,terms)))
Path('results/E'+sys.argv[1]+'/near.json').write_text(json.dumps(r,indent=2))
for a in r.values():print(str(a)[:175].strip())
print('Screened',sum(isinstance(x,list) for x in r.values()),'of five searches, no priority claim')
