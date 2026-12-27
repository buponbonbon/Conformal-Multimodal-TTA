# RUN 273f Follow exact IIS title and report identifiers, avoid unrelated 2008 paper.
# RUN 273e Retry author index using stdlib only, require matching title in extracted text.
# RUN 273d Inspect author publication pages for actual open links and retrieve matching public preprints.
import re,hashlib,subprocess
from urllib.parse import urljoin
from urllib.request import urlopen
from pathlib import Path
for i,(url,term) in enumerate([('https://research.nii.ac.jp/~uno/works.htm','enumerating minimal explanations'),('https://www2.mathematik.tu-darmstadt.de/~pfetsch/publications.html','on the maximum feasible subsystem problem')]):
    html=urlopen(url,timeout=15).read().decode(errors='replace')
    m=re.search(term.replace(' ',r'\s+'),html,re.I)
    if not m:
        print('not found',url)
        continue
    chunk=html[m.start()-250:m.end()+1400]
    print(url,' '.join(chunk.split())[:1400])
    urls=[urljoin(url,x) for x in re.findall(r'href="([^"]+\.pdf)"',chunk,re.I)]
    if i:urls+=['https://citeseerx.ist.psu.edu/document?repid=rep1&type=pdf&doi='+v for v in ['10.1.1.7.4282','10.1.1.90.593']]
    for link in urls:
        try:
            raw=urlopen(link,timeout=12).read()
            txt=subprocess.check_output(['pdftotext','-','-'],input=raw,stderr=subprocess.DEVNULL)
            if term in ' '.join(txt.decode().lower().split())[:700]:
                print('verified',link,hashlib.sha256(raw).hexdigest())
                Path('/tmp/author%d.txt'%i).write_bytes(txt)
                break
        except Exception as e:print(str(e))
print('Full text availability requires title check')
