from pathlib import Path
import csv,sys,json,time,urllib.request as u,urllib.parse as p
sys.path.insert(0,'paper')
from check_doi import entries,normalize
old={r['key']:r for r in csv.DictReader(open('results/E176/ledger.csv'))}
fresh={k for k,d,t,x in map(json.loads,open('results/E188/current.jsonl')) if t==True}
fresh.update(k for k,v in json.load(open('results/E189/metadata.json')).items() if isinstance(v,dict) and k in old)
indexes=json.load(open('results/E184/links.json'))
out=Path('results/E191')
extra={}
with (out/'ledger.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['key','doi','source','title'])
 for r in entries():
    k,d,t=r['key'],r['DOI'],r['title']
    if k in old:
        assert old[k]['doi']==d.lower() and normalize(t)==normalize(old[k]['title'])
        source=old[k]['source']
        if d and k not in fresh:
            try:
                query=p.urlencode({'filter':'doi:'+d,'select':'DOI,title,updated-by,update-to','rows':1})
                meta=json.load(u.urlopen('https://api.crossref.org/works?'+query,timeout=8))['message']['items'][0]
                extra[k]=meta
                if normalize(meta['title'][0])==normalize(t) and meta['DOI'].lower()==d.lower():fresh.add(k)
            except Exception as e:extra[k]=str(e)
            time.sleep(1.5)
        if k in fresh:source+=' + current'
    else:
        assert any(normalize(t) in normalize(s) for s in indexes.values())
        source='E184 publisher index'
    w.writerow([k,d,source,t])
(out/'final.json').write_text(json.dumps(extra,indent=2)+'\n')
