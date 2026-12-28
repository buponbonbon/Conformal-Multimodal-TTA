# RUN 373 Parallel overlap review for buying vs relabelling, with decision summaries for E369, E370 and E372.
import json,sys,urllib.request as u,urllib.parse as q,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
out=Path('results/E'+sys.argv[1])
def fetch(pair):
    key,url=pair
    try:
        data=u.urlopen(url,timeout=14).read()
        ans=[key,url,hashlib.sha256(data).hexdigest()]
        if data.startswith(b'%PDF'):
            txt=subprocess.check_output(['pdftotext','-','-'],input=data).decode(errors='replace')
            Path('/tmp/v7'+key).write_text(txt)
            ans.append(' '.join(txt.split())[:200])
        elif key=='epmc':
            for item in json.loads(data)['resultList']['result'][:3]:
                ans.append([item.get(t) for t in ['authorString','title','doi','pmcid']])
                if item.get('pmcid'):
                    raw=u.urlopen('https://www.ebi.ac.uk/europepmc/webservices/rest/'+item['pmcid']+'/fullTextXML',timeout=10).read()
                    Path('/tmp/v7epmc').write_bytes(raw)
                    ans.append(hashlib.sha256(raw).hexdigest());break
        elif key.startswith('cross'):
            for item in json.loads(data)['message']['items']:
                ans.append([item.get(t) for t in ['title','DOI']])
        else:ans.append(json.loads(data)['message']['title'])
        return ans
    except Exception as ex:return locals().get('ans',[key,url])+[str(ex)[:90]]
jobs=[('lab','https://arxiv.org/pdf/2301.11856'),('epmc','https://www.ebi.ac.uk/europepmc/webservices/rest/search?query='+q.quote('TITLE:"Active label cleaning"')+'&format=json'),('nature','https://api.crossref.org/works/10.1038/s41467-022-28818-3')]
for i,t in enumerate(['repeated labelling noisy labels active learning','buy labels relabel active learning oracle cost','active label cleaning resource constraints']):
    jobs.append(('cross'+str(i),'https://api.crossref.org/works?rows=3&query.bibliographic='+q.quote(t)))
with ThreadPoolExecutor(5) as pool:
    results=pool.map(fetch,jobs)
    a=pd.read_csv('results/E369/curve.csv')
    b=pd.read_csv('results/E370/curve.csv')
    assert a.drop(columns='pure').equals(b.drop(columns='pure'))
    for df in (a,b):
        for e,g in df.groupby('errors'):
            v=g.joint-g.pure
            print(e,'joint/pure',g.joint.sum(),g.pure.sum(),'wins/ties/losses',sum(v>0),sum(v==0),sum(v<0),'mixed',sum((g.purchases>0)&(g.reviews>0)))
    df=pd.read_csv('results/E372/cases.csv')
    print('case totals',df.groupby('source')[['joint','matched_pure']].sum().to_dict())
    (out/'screen.json').write_text(json.dumps(list(results),indent=2))
print('PASS matched controls aligned, overlap candidates recorded')
