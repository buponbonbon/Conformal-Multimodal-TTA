# RUN 388 Parallel targeted section check. Verify full-text identities and locate definitions and closest confounds. No priority claim.
import subprocess as sp,json,urllib.request as u,hashlib,re,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
items=json.loads(Path('results/E381/sources.json').read_text())[6:10]
def read(item):
    url,sha,*_=item
    try:
        b=u.urlopen(url,timeout=18).read()
        assert hashlib.sha256(b).hexdigest()==sha
        pages=sp.check_output(['pdftotext','-','-'],input=b).decode(errors='replace').split('\f')
        keys=['adaptive submodularity','equivalence class','re-label','unbiased','test loss','AUROC','ROC curve','verification','worst.case']
        pages=[' '.join(x.split()) for x in pages]
        evidence={}
        for key in keys:
            loc=[i+1 for i,x in enumerate(pages) if re.search(key,x,re.I)]
            evidence[key]=loc[:6]
        Path('/tmp/v8-'+url.split('/')[-1]).write_text('\n'.join(pages))
        return url,sha,evidence
    except Exception as err:return url,str(err)
def nature():
    url='https://api.crossref.org/works/10.1038/s41598-024-58633-3'
    try:
        j=json.loads(u.urlopen(url,timeout=15).read())['message']
        return url,j['title'],[i.get('family') for i in j['author']]
    except Exception as err:return url,str(err)
with ThreadPoolExecutor(5) as pool:
    n=pool.submit(nature)
    data=list(pool.map(read,items))+[n.result()]
Path('results/E'+sys.argv[1]+'/pages.json').write_text(json.dumps(data,indent=2))
print('Verified full-text identities',sum(len(x)==3 for x in data[:4]),'of four. HOLD priority.')
