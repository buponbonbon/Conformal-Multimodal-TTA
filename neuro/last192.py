from urllib.request import urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import json,re
from pathlib import Path
ids=['10.1038/s41591-021-01595-0','10.1038/s42256-024-00834-6']
urls=[s for d in ids for s in ['https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urlencode({'query':'DOI:'+d,'format':'json'}),'https://www.nature.com/articles/'+d.split('/')[1],'https://api.crossref.org/works/'+d+'/transform/application/vnd.citationstyles.csl+json']]
def get(url):
 try:
    res=urlopen(url,timeout=15).read().decode(errors='replace')
    if 'nature.com' in url:return re.findall(r'<meta name="citation_(?:doi|title)"[^>]+>',res)[:3]
    x=json.loads(res)
    if 'ebi.ac.uk' in url:return [(v.get('doi'),v.get('title'),v.get('pmid')) for v in x['resultList']['result']]
    return [x.get('DOI'),x.get('title'),x.get('updated-by')]
 except Exception as e:return str(e)
with ThreadPoolExecutor(3) as p:Path('results/E192/check.json').write_text(json.dumps(dict(zip(urls,p.map(get,urls))),indent=1)+'\n')
