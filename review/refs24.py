# RUN 505 Reference and journal guide metadata audit.
from pathlib import Path
import urllib.request as u,sys,zipfile,re,html,json
from concurrent.futures import ThreadPoolExecutor
with zipfile.ZipFile('results/E502/source.zip') as z:
    lines=[a.split('1.5em ')[1] for a in z.read('apa-refs.tex').decode().splitlines() if 'hangindent' in a]
extra=iter(['https://arxiv.org/abs/2301.11856','https://doi.org/10.1613/jair.3278','https://arxiv.org/abs/1010.3091','https://arxiv.org/abs/2207.08815'])
urls=[re.search(r'https[^}]+',a)[0] if 'https' in a else next(extra) for a in lines]
urls+=['https://www.sciencedirect.com/journal/expert-systems-with-applications/publish/guide-for-authors','https://api.datacite.org/dois/10.5281/zenodo.23812960']
def get(url):
    link=url.replace('doi.org/10.48550/arXiv.','arxiv.org/abs/').replace('doi.org/10.','api.crossref.org/works/10.')
    try:
        raw=u.urlopen(link,timeout=15).read().decode()
        if 'crossref' in link:
            m=json.loads(raw)['message']
            return {k:m.get(k) for k in ['title','volume','issue','page','article-number','published','abstract']}|{'authors':[[a.get('family'),a.get('given')] for a in m.get('author',[])]}
        if 'datacite' in link:return json.loads(raw)['data']['attributes']['titles']
        return html.unescape(' '.join(re.findall(r'<title[^>]*>(.*?)</title>',raw,re.S|re.I)[0].split()))
    except Exception as e:return str(e)
with ThreadPoolExecutor(6) as pool:res=list(pool.map(get,urls))
Path('results/E'+sys.argv[1]+'/metadata.json').write_text(json.dumps(dict(zip(urls,res)),indent=2))
for i,z in enumerate(res):print(i+1,str(z.get('title') if isinstance(z,dict) else z)[:100].strip())
print('Screened',len(lines),'entries and two access checks')
