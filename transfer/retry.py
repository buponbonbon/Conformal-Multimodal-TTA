from pathlib import Path
import json,urllib.parse as p,urllib.request as u,time
out=Path('results/E082')
out.mkdir()
with (out/'titles.tsv').open('w') as f:
 for q in ['label errors model comparison','AUROC label flipping','AUC partial verification','AUC label budget','certificates infeasibility optimization','proof logging integer programming','decision dependent uncertainty budget','robustness radius combinatorial','model ranking label noise','verifying integer programming results','certifying solutions mixed integer programs','robust combinatorial optimization variable budgeted uncertainty','the price of robustness','certified model ranking','label efficient model evaluation','AUC label corruption','robustness model selection label noise']:
  for db in ['openalex','crossref']:
   if db=='crossref' and q not in ['verifying integer programming results','certifying solutions mixed integer programs','the price of robustness','certified model ranking','label efficient model evaluation']:continue
   oa=db=='openalex'
   url='https://api.openalex.org/works?'+p.urlencode(dict(filter='title.search:'+q,select='title,doi,id',per_page=10)) if oa else 'https://api.crossref.org/works?'+p.urlencode({'query.title':q,'rows':5,'filter':'type:journal-article','select':'title,DOI'})
   try:
    a=json.load(u.urlopen(url,timeout=12))
    rows=a['results'] if oa else a['message']['items']
    for r in rows:print(q,db,' '.join((r['title'] if oa else r['title'][0]).split()),r.get('doi') or r.get('DOI') or r.get('id'),sep='\t',file=f,flush=True)
    print(db,q,len(rows),flush=True)
   except Exception as e:print(db,q,e,flush=True)
   time.sleep(.6)
