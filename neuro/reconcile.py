import csv,re,json,html,sys,urllib.request as u,urllib.parse as url
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'paper')
from check_doi import normalize as norm
rows=list(csv.DictReader(open('results/E161/refs.csv')))
bib={s.split(',',1)[0].split('{')[1]:s for s in Path('paper/references.bib').read_text().split('@')[1:]}
old={r['key']:r for r in csv.DictReader(open('paper/doi-audit.csv'))}
meta={**json.load(open('results/E137/metadata.json')),**json.load(open('results/E140/meta.json'))}
def lookup(r):
 k,t,d=r['key'],r['title'],r['doi']
 if d:
    if r['live']=='MATCH':return k,'live',d
    if 'matched' in r['legacy'] and norm(t)==norm(old[k]['title']):return k,'archive',d
    a=meta.get(d.lower(),{})
    return k,('archive' if a.get('DOI','').lower()==d.lower() and norm(t)==norm(a['title'][0]) else 'review'),d
 m=re.search(r'url\s*=\s*\{([^}]+)',bib[k])
 link=m[1] if m else 'https://api.crossref.org/works?query.title='+url.quote(t)+'&rows=3'
 try:
    data=u.urlopen(link,timeout=12).read().decode(errors='replace')
    if not m:
        for x in json.loads(data)['message']['items']:
            if norm(x.get('title',[''])[0])==norm(t):return k,'found DOI',x['DOI']
        return k,'review',link
    return k,'title on page' if norm(t) in norm(html.unescape(data)) else 'page only',link
 except Exception as e:return k,str(e),link
with open('results/E162/check.csv','w') as f,ThreadPoolExecutor(3) as p:
 w=csv.writer(f,lineterminator='\n');w.writerow(['key','status','locator'])
 for x in p.map(lookup,rows):w.writerow(x);f.flush()
