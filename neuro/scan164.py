import csv,json,time,urllib.request as u,urllib.parse as p,sys
from pathlib import Path
q=['optimal sparse decision trees dynamic programming','decision diagrams decision tree optimization','symmetry reduction stochastic Boolean function evaluation','adaptive stochastic function certification','optimal decision tree SAT depth constraints','desirability simple games shift maximal coalitions','MurTree optimal classification trees','Graph-based algorithms for boolean function manipulation']
a={}
for t in q+[x['title'] for x in csv.DictReader(open('results/E161/refs.csv')) if x['doi'].startswith(('10.48550','10.5281'))]:
 try:
    opts={'query.title':t,'rows':6,'select':'title,DOI,published,container-title,author'}
    if t in q[:5]:opts['filter']='from-pub-date:2024-01-01'
    a[t]=json.load(u.urlopen('https://api.crossref.org/works?'+p.urlencode(opts),timeout=9))['message']['items']
 except Exception as e:a[t]=str(e)
 Path('results/E'+sys.argv[1]+'/scan.json').write_text(json.dumps(a,indent=1)+'\n')
 time.sleep(.65)
