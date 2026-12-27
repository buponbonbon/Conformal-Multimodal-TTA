import re,json,urllib.request as u,csv
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
src={x['key']:'https://arxiv.org/abs/'+x['doi'].split('.')[-2][-4:]+'.'+x['doi'].split('.')[-1] for x in csv.DictReader(open('results/E161/refs.csv')) if x['doi'].startswith('10.48550/')}
src.update(ja='https://api.crossref.org/works/10.1613/jair.3278',nih='https://api.github.com/repos/iachas/nih-chest-xray-labels/git/trees/e5597f2abc6c8dcb0fb6e4884720cd5965e2ddd4?recursive=1',ml='https://proceedings.mlr.press/v125/',dl='https://api.crossref.org/works/10.1609/aaai.v34i04.5711')
def fetch(k):
 try:
    s=u.urlopen(src[k],timeout=10).read().decode()
    if k in ['dl','ja']:
        a=json.loads(s)['message']
        return {i:a.get(i) for i in ['title','author','DOI','volume','page','published','container-title']}
    if k=='nih':return [x['path'] for x in json.loads(s)['tree']][:25]
    if k=='ml':
        i=s.lower().find('budget learning via bracketing')
        return s[i:i+550] or 'not found'
    return [t[:320] for t in s.splitlines() if 'journal-ref' in t or 'citation_' in t and ('doi' in t or 'title' in t or 'journal' in t)]
 except Exception as e:return str(e)
with ThreadPoolExecutor(3) as pool:
 Path('results/E170/publisher.json').write_text(json.dumps(dict(zip(src,pool.map(fetch,src))),indent=2)+'\n')
