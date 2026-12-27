import urllib.parse as p,urllib.request as u,json,time
from pathlib import Path
qs=['certificates budgets selective prediction how many labels does model choice need','joint label acquisition lower bound active model comparison','minimum certificate complexity partial assignments multi output Boolean functions','cost efficient evaluation multiple classifiers active testing reuse labels','AUC comparison verification bias selective missing labels confidence bounds','prelabel budget lower bounds model auditing certificates']
a={}
for q in qs:
 try:
    x=json.load(u.urlopen('https://api.crossref.org/works?'+p.urlencode({'query.bibliographic':q,'rows':6,'select':'title,DOI,published'}),timeout=7))
    a[q]=x['message']['items']
 except Exception as e:a[q]=str(e)
 Path('results/E202/queries.json').write_text(json.dumps(a,indent=1)+'\n')
 time.sleep(.8)
