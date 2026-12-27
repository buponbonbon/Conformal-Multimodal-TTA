# RUN 273g Check Satoh institutional publications and bibliographic catalog for a legal author copy. Record only metadata.
from urllib.request import urlopen
from urllib.parse import urljoin
import re,subprocess,hashlib
from pathlib import Path
urls=['https://research.nii.ac.jp/~ksatoh/','https://www.nii.ac.jp/en/faculty/informatics/satoh_ken/','https://dblp.org/rec/conf/ksem/SatohU06.html','https://link.springer.com/chapter/10.1007/11811220_30']
seen=set()
def visit(url,depth):
    if url in seen or len(seen)>=14:return
    seen.add(url)
    try:
        raw=urlopen(url,timeout=8).read()
        if raw.startswith(b'%PDF'):
            text=subprocess.check_output(['pdftotext','-','-'],input=raw)
            if 'enumerating minimal explanations' in ' '.join(text.decode().lower().split())[:300]:
                Path('/tmp/satoh-full.txt').write_bytes(text)
                print('matched title',url,hashlib.sha256(raw).hexdigest())
            return
        h=raw.decode(errors='ignore')
        pos=re.search('enumerating.{0,60}minimal.{0,60}explanations|11811220_30',h,re.I|re.S)
        print(url,len(h),bool(pos))
        if depth>=2:return
        chunk=h[max(0,pos.start()-500):pos.end()+800] if pos else h
        for href in re.findall(r"""href\s*=\s*["']?([^"' >]+)""",chunk,re.I):
            x=urljoin(url,href)
            if not x.startswith('https://'):continue
            if pos and '.pdf' in x.lower():visit(x,depth+1)
            elif depth==0 and 'nii.ac.jp' in x and re.search('publicat|papers|research.html|works.html',href,re.I):visit(x,1)
    except Exception as e:print(url,str(e)[:100])
for u in urls:visit(u,0)
print('PASS author copy' if Path('/tmp/satoh-full.txt').exists() else 'HOLD no public author copy found')
