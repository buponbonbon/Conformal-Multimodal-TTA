import re,json,urllib.request as u,concurrent.futures as cf
from pathlib import Path
def look(item):
 k,doi=item
 try:
    if doi.lower().startswith(('10.48550','10.5281')):
        return json.load(u.urlopen('https://api.datacite.org/dois/'+doi,timeout=13))['data']['attributes']['titles'][0]['title']
    return json.load(u.urlopen('https://api.crossref.org/works/'+doi,timeout=13))['message']['title'][0]
 except Exception as e:return str(e)
refs={}
for block in re.split('(?=^@)',Path('eswa-paper/references.bib').read_text(),flags=re.M):
 m=re.search(r'doi\s*=\s*\{([^}]+)',block,re.I)
 if m:refs[block.split('{')[1].split(',')[0]]=m[1]
with cf.ThreadPoolExecutor(3) as pool:
 with open('results/E247/records.json','w') as f:json.dump({k:[refs[k],v] for k,v in zip(refs,pool.map(look,refs.items()))},f,indent=1)
