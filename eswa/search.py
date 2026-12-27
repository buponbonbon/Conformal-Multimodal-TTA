import urllib.parse as p,urllib.request as u,json,time
from pathlib import Path
qs=['reusable holdout adaptive data analysis','active model selection testing classifiers label efficient comparative evaluation','efficient evaluation model updates regression testing machine learning','incremental verification neural network updates reuse certificates','certified model ranking limited label errors','active testing sample efficient model evaluation','Bayesian comparison classifiers active testing model selection','efficient model evaluation model reuse labeled test data']
a={}
for q in qs:
 try:
    x=json.load(u.urlopen('https://api.crossref.org/works?'+p.urlencode({'query.bibliographic':q,'rows':6,'select':'title,DOI,published'}),timeout=7))
    a[q]=x['message']['items']
 except Exception as e:a[q]=str(e)
 Path('results/E193/queries.json').write_text(json.dumps(a,indent=1)+'\n')
 time.sleep(.8)
