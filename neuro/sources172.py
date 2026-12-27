from urllib.request import urlopen
from urllib.parse import urlencode,quote
import re,json,csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
q=[x['title'] for x in csv.DictReader(open('results/E161/refs.csv')) if x['doi'].startswith(('10.48550','10.5281'))]
q+=['optimal decision trees under depth constraints 2025','stochastic Boolean function evaluation two queries adaptivity','optimal decision trees subproblem equivalence 2024','partial order query complexity monotone Boolean functions','drafting decision trees using SAT 2025']
def fetch(t):
 a={}
 for key,url in [('oa','https://api.openalex.org/works?'+urlencode({'filter':'title.search:'+t,'select':'title,doi,publication_year','per_page':4})),('dblp','https://dblp.org/search/publ/api?'+urlencode({'q':t,'format':'json','h':4}))]:
    try:
        d=json.load(urlopen(url,timeout=6))
        a[key]=d['results'] if key=='oa' else [x['info'] for x in d['result']['hits'].get('hit',[])]
    except Exception as e:a[key]=str(e)
 return a
with ThreadPoolExecutor(4) as p:
 a=dict(zip(q,p.map(fetch,q)))
for t in ['https://dblp.org/rec/journals/jair/GolovinK11.bib','https://proceedings.mlr.press/v125/gangrade20a.html','https://arxiv.org/abs/2004.06298','https://arxiv.org/abs/2212.02370','https://arxiv.org/abs/1003.3967','https://arxiv.org/abs/0809.0519']:
 try:
    s=urlopen(t,timeout=9).read().decode()
    a[t]=s[:900] if '.bib' in t else [x[:220] for x in re.findall(r'(?:<title>.*?</title>|<td class="tablecell comments[^>]*>.*?</td>|<td class="tablecell jref[^>]*>.*?</td>|<meta name="citation_doi"[^>]*>)',s,re.S)]
 except Exception as e:a[t]=str(e)
Path('results/E172/report.json').write_text(json.dumps(a,indent=1)+'\n')
