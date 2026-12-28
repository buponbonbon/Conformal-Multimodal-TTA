# RUN 341 Parallel prior-art screening for A-D and census of open E334 portfolio sizes.
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,urllib.request as u,urllib.parse as q,subprocess
from collections import Counter
def fetch(item):
    key,url=item
    try:
        raw=u.urlopen(url,timeout=12).read()
        if raw.startswith(b'%PDF'):
            txt=subprocess.check_output(['pdftotext','-','-'],input=raw).decode(errors='replace')
            open('/tmp/v6'+key,'w').write(txt)
            info=' '.join(txt.split())[:180]
        else:
            obj=json.loads(raw)
            if 'results' in obj:info=[(x.get('title'),x.get('doi')) for x in obj['results'][:4]]
            else:info=obj.get('open_access',{})
        return key,url,hashlib.sha256(raw).hexdigest(),info
    except Exception as e:return key,type(e).__name__,str(e)[:80]
jobs=[('kub','https://arxiv.org/pdf/2609.18622'),('xai','https://arxiv.org/pdf/2106.01431'),('mus','https://arxiv.org/pdf/1705.10800'),('satoh','https://api.openalex.org/works/https://doi.org/10.1007/11811220_30'),('satohpdf','https://link.springer.com/content/pdf/10.1007/11811220_30.pdf')]
for i,term in enumerate(['AUC label uncertainty worst case bounds','robust explanations hitting set feature attribution','minimum cost certificate error tolerant query complexity','enumerate minimal unsatisfiable subsets maximal satisfiable subsets']):
    jobs.append((str(i),'https://api.openalex.org/works?search='+q.quote(term)+'&per_page=4'))
with ThreadPoolExecutor(5) as ex:
    future=ex.submit(lambda: list(ex.map(fetch,jobs)))
    import sys
    sys.path.insert(0,'v5')
    from survivors import *
    old=read('334')
    extra=defaultdict(list)
    for line in open('results/E334/delta.jsonl'):
        name,b,J,v=json.loads(line)
        if J!='rows':extra[name].append((sum(1<<i for i in J),b))
    counts=Counter()
    for m in (10,20):
        for name,y,d,G,H,starts,groups in survivors(m):
            for mask,b in extra[name]:starts[mask]=max(starts[mask],b+1)
            for j in range(m):
                z=starts.reshape(-1,2,1<<j)
                np.maximum(z[:,0],z[:,1],out=z[:,1])
            for b in GRID:
                l,h=old[name,b]
                if l<h:
                    n=int(sum(starts[groups[h]]<=b))
                    counts[next(t for t in [0,1,3,10,100,1000,1000000] if n<=t)]+=1
    for row in future.result():print(json.dumps(row,ensure_ascii=False))
    print('Open cells by survivor ceiling',sorted(counts.items()))
