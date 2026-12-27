import urllib.request as u,urllib.parse as p,json,csv,time
from pathlib import Path
queries=['optimal adaptive query trees stochastic Boolean function evaluation','desirability relation Boolean functions optimal querying order','fixed budget stochastic Boolean function evaluation adaptivity','query complexity of simple games complete simple games','decision tree depth parameterized complexity monotone functions','adaptive test selection budget limited optimal decision trees','near optimal adaptive testing model selection labels']
queries += [r['title'] for r in csv.DictReader(open('results/E176/ledger.csv')) if r['doi'].startswith(('10.48550','10.5281'))]
out={}
for q in queries:
 try:
    url='https://api.crossref.org/works?'+p.urlencode({'query.bibliographic':q,'rows':8,'select':'title,DOI,published,container-title'})
    out[q]=json.load(u.urlopen(url,timeout=7))['message']['items']
 except Exception as e:out[q]=str(e)
 Path('results/E180/prior.json').write_text(json.dumps(out,indent=1)+'\n')
 time.sleep(.6)
