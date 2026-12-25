import urllib.request as u,json
from pathlib import Path
d='10.5281/zenodo.25139963'
data={}
for k,url in [('zenodo','https://zenodo.org/api/records/25139963'),('datacite','https://api.datacite.org/dois/'+d),('openalex','https://api.openalex.org/works/https://doi.org/'+d)]:
 try:
    a=json.load(u.urlopen(url,timeout=10))
    if k=='zenodo':data[k]={key:a['metadata'].get(key) for key in ['creators','title','doi','publication_date']}
    if k=='datacite':data[k]={key:a['data']['attributes'].get(key) for key in ['titles','creators','publicationYear','doi']}
    if k=='openalex':data[k]=[a['title'],a['doi'],a['publication_year'],[b['author']['display_name'] for b in a['authorships']]]
 except Exception as e:data[k]=str(e)
Path('results/E143/metadata.json').write_text(json.dumps(data,indent=2)+'\n')
