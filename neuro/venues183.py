from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
import re,json,html
urls=['https://proceedings.mlr.press/v'+str(i)+'/' for i in [235,238,247,258,267,291]]+['https://proceedings.neurips.cc/paper_files/paper/'+str(i) for i in [2024,2025]]+['https://www.ijcai.org/proceedings/'+str(i)+'/' for i in [2024,2025]]+['https://www.jmlr.org/papers/v'+str(i)+'/' for i in [25,26,27]]
def fetch(url):
 try:
    s=urlopen(url,timeout=14).read().decode(errors='replace')
    lines=[html.unescape(re.sub('<[^>]+>','',l)).strip() for l in s.splitlines()]
    return dict(length=len(s),hits=[l[:250] for l in lines if re.search(r'decision trees?|stochastic boolean|adaptivity gap|active model selection|adaptive testing|active testing|test selection|query strateg|classifier evaluation|label audit|budgeted evaluat',l,re.I)][:50])
 except Exception as e:return str(e)
with ThreadPoolExecutor(5) as p:Path('results/E183/venues.json').write_text(json.dumps(dict(zip(urls,p.map(fetch,urls))),indent=1)+'\n')
