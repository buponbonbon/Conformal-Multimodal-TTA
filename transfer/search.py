from urllib.request import urlopen
from urllib.parse import urlencode
import json,csv,time,sys
from pathlib import Path
out=Path('results')/sys.argv[1]
out.mkdir()
Q=['"AUC" "label errors" "model comparison"','"AUROC" "label flipping"','"AUC" "partial verification" bounds','"AUC" "test set" "label budget"','"robust optimization" "certificates of infeasibility"','"proof logging" "integer programming"','"decision dependent" "uncertainty budget" robustness','"robustness radius" "combinatorial optimization"','"model ranking" "label noise" evaluation','"AUC" "adversarial label" ranking','"verification" "budgeted uncertainty" "inverse"']
with (out/'hits.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n')
 for q in Q:
  for db in ['openalex','crossref']:
   try:
    oa=db=='openalex'
    url=('https://api.openalex.org/works?' + urlencode(dict(search=q,per_page=10,select='doi,title,publication_year,id')) if oa else 'https://api.crossref.org/works?'+urlencode({'query.bibliographic':q.replace('"',''),'rows':7,'select':'DOI,title'}))
    a=json.load(urlopen(url,timeout=12))
    rows=a['results'] if oa else a['message']['items']
    for r in rows:w.writerow([db,q,' '.join(((r.get('title') if oa else r.get('title',[''])[0]) or '').split()),(r.get('doi') or r.get('DOI') or r.get('id') or '').strip()])
    print(db,q,len(rows),flush=True)
   except Exception as e:print(db,q,e,flush=True)
   time.sleep(.3)
