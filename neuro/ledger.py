import sys,csv,json
from pathlib import Path
sys.path.insert(0,'paper')
from check_doi import entries,normalize
def rows(path):return {x['key']:x for x in csv.DictReader(open(path))}
prior=rows('results/E161/refs.csv')
checks=rows('results/E162/check.csv')
lookup={x['DOI'].lower():x['title'][0] for items in json.load(open('results/E164/scan.json')).values() if isinstance(items,list) for x in items if 'DOI' in x and 'title' in x}
lookup['10.1609/aaai.v34i04.5711']=json.load(open('results/E170/publisher.json'))['dl']['title'][0]
with open('results/E'+sys.argv[1]+'/ledger.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['key','doi','source','title'])
 for r in entries():
    k,d,t=r['key'],r['DOI'].lower(),r['title']
    if d in lookup and normalize(lookup[d])==normalize(t):src='E170' if k=='dlBench' else 'E164'
    elif k in prior and prior[k]['doi'].lower()==d and normalize(t)==normalize(prior[k]['title']):
        src={'live':'E161','archive':'E162 archived','title on page':'E162 page'}.get(checks[k]['status'],'review')
    else:src='review'
    src={'labels':'E170 pinned mirror','goBench':'E163 publisher','bracketCE':'E174 publisher'}.get(k,src)
    w.writerow([k,d,src,t])
