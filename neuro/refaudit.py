import re,csv,sys,concurrent.futures as cf
from pathlib import Path
sys.path.insert(0,'paper')
from check_doi import check,normalize
out=Path('results/E'+sys.argv[1])
old={r['key']:r for r in csv.DictReader(open('paper/doi-audit.csv'))}
def test(s):
    k=s.split(',',1)[0].split('{')[1]
    def field(n):
        m=re.search(r'\b'+n+r'\s*=\s*\{(.*?)\}(?=\s*[,}])',s,re.S|re.I)
        return m[1].replace('{','').replace('}','').replace('\\&','&') if m else ''
    d=field('doi');t=field('title')
    prev=old.get(k,{})
    result='no DOI listed'
    if d:
        try:result=check(dict(DOI=d,title=t))
        except Exception as e:result='UNRESOLVED '+str(e)
    return k,field('year'),d,prev.get('live_registry','') if prev.get('DOI','').lower()==d.lower() else '',result,t
with open(out/'refs.csv','w') as f,cf.ThreadPoolExecutor(4) as pool:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['key','year','doi','legacy','live','title'])
 for row in pool.map(test,Path('paper/references.bib').read_text().split('@')[1:]):
    w.writerow(row);f.flush()
