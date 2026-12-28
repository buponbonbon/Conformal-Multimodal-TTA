# RUN 345b Resolve overlap module collision, unchanged protocol and thresholds.
# RUN 345 Robustness of the 72 historical fixed-budget witnesses at 0,1,2,5,10 label errors. Author-index and proceedings review concurrently.
from live import *
from robust import certified
from fixed import bundle
from screen6 import work
from concurrent.futures import ThreadPoolExecutor
import re
def literature():
    jobs=[('pub','https://jpmarquessilva.github.io/publications/')]
    jobs += [('ij'+str(y),'https://www.ijcai.org/proceedings/'+str(y)+'/') for y in (2020,2021,2022,2023,2024)]
    with ThreadPoolExecutor(4) as pool:
        metadata=list(pool.map(work,jobs))
        chosen={}
        for key,url in jobs:
            file=Path('/tmp/ref6'+key)
            if not file.exists():continue
            src=file.read_text()
            for hit in re.finditer(r'formal explanations|abductive explanations|hitting set duality|minimal unsatisfiable|contrastive explanations|adversarial examples and explanations|explanations and adversarial|enumerating minimal|robust explanations|threshold classifiers',src,re.I):
                if key=='pub':
                    block=src[src.rfind('<li',0,hit.start()):src.find('</li>',hit.end())]
                    if len(block)>16000:continue
                    href=re.findall(r'href="([^"]*(?:arxiv.org/(?:abs|pdf)/[^"]+|\.pdf))"',block,re.I)
                    if href:
                        from urllib.parse import urljoin
                        link=urljoin(url,href[0]).replace('/abs/','/pdf/').replace('http://','https://')
                        if link not in chosen:chosen[link]=key+str(len(chosen))
                else:
                    links=re.findall(r'href="([^"]*?\d+\.pdf)"',src[hit.end():hit.end()+1400],re.I)
                    if links:
                        from urllib.parse import urljoin
                        link=urljoin(url,links[0])
                        chosen[link]=key+str(len(chosen))
        metadata+=list(pool.map(work,[(v,k) for k,v in list(chosen.items())[:15]]))
        return metadata
with ThreadPoolExecutor(1) as pool:
    pending=pool.submit(literature)
    obj=bundle();tot=np.zeros(5,int)
    out=Path('results/E'+sys.argv[1])
    with open(out/'resilience.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['name','budget','e0','e1','e2','e5','e10'])
        for m in [10,20]:
            for name,s,y,d,o in panels(m):
                if name in obj:o=obj[name]['anchor']
                S=np.zeros(1024,bool);S[o['rows']]=True
                assert S.sum()<=716
                c=[int(certified(d,y,S,e).sum()) for e in [0,1,2,5,10]]
                assert c[0]==o['lo'] and max(np.diff(c))<=0
                w.writerow([name,int(S.sum()),*c]);tot+=c
    (out/'prior.json').write_text(json.dumps(pending.result(),indent=2))
    print('PASS fixed-witness retained decisions at 0/1/2/5/10',*tot)
