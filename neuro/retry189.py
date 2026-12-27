import json,time,urllib.request as u,urllib.parse as p,re
from pathlib import Path
a=list(map(json.loads,open('results/E188/current.jsonl')))
targets=[(k+'-notice',r['DOI']) for k,d,t,v in a if isinstance(v,dict) for r in v.get('updated-by',[])]+[(k,d) for k,d,t,v in a if t!=True]
out={}
for k,d in targets:
 try:
    row=json.load(u.urlopen('https://api.crossref.org/works/'+p.quote(d.lower(),safe='/'),timeout=6))['message']
    out[k]={l:row.get(l) for l in ['title','DOI','subtitle','updated-by','update-to']}
 except Exception as e:out[k]=str(e)
 Path('results/E189/metadata.json').write_text(json.dumps(out,indent=2)+'\n')
 time.sleep(1.2)
for i,url in enumerate(['https://www.springer.com/journal/10489/submission-guidelines','https://link.springer.com/journal/10489']):
 try:
    s=u.urlopen(url,timeout=9).read().decode()
    a=[re.sub('<[^>]*>',' ',t).strip()[:280] for t in s.splitlines() if re.search('abstract|peer review|blind|word limit|keywords',t,re.I)]
    data='\n'.join(a)[:1600]
 except Exception as e:data=str(e)
 Path('results/E189/guide'+str(i)+'.txt').write_text(data.strip()+'\n')
