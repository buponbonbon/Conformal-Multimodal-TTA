import urllib.request as u,urllib.parse as q,hashlib,json,re,subprocess
from concurrent.futures import ThreadPoolExecutor
def work(item):
    name,url=item
    try:
        raw=u.urlopen(url,timeout=9).read()
        if raw.startswith(b'%PDF'):
            txt=subprocess.check_output(['pdftotext','-','-'],input=raw).decode(errors='replace')
            open('/tmp/ref6'+name,'w').write(txt)
            info=' '.join(txt.split())[:170]
        elif 'crossref' in url:
            info=[(x.get('title'),x.get('DOI')) for x in json.loads(raw)['message']['items'][:3]]
        else:
            txt=raw.decode(errors='replace')
            open('/tmp/ref6'+name,'w').write(txt)
            info=[x for x in re.findall(r'href=["\x27]([^"\x27]+)',txt) if any(t in x.lower() for t in ['marco','mus','hitting','explan','pdf'])][:16]
        return [name,url,hashlib.sha256(raw).hexdigest(),info]
    except Exception as e:return [name,str(e)[:90]]
def review():
    jobs=[('marco','https://sun.iwu.edu/~mliffito/marco/'),('ml','https://sun.iwu.edu/~mliffito/publications/'),('marques','https://jpmarquessilva.github.io/'),('reiter','https://www.cs.toronto.edu/~reiter/DIAGNOSIS/diagnosis.pdf'),('knn','https://arxiv.org/pdf/2105.11768')]
    for i,title in enumerate(['On Relating Explanations and Adversarial Examples','robust explanations hitting sets','Minimum cost test cover fault tolerant','AUC with missing labels sharp bounds']):
        jobs.append((str(i),'https://api.crossref.org/works?rows=3&query.title='+q.quote(title)))
    with ThreadPoolExecutor(5) as pool:return list(pool.map(work,jobs))
