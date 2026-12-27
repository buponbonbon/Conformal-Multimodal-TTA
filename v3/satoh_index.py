# RUN 273h Inspect exact Satoh entry including unquoted links and author-hosted manuscript formats.
import re,subprocess,hashlib
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urljoin
url='https://research.nii.ac.jp/~ksatoh/'
html=urlopen(url,timeout=15).read().decode(errors='replace')
for pos in re.finditer('enumerating.{0,60}minimal.{0,60}explanations|11811220_30',html,re.I|re.S):
    text=html[max(0,pos.start()-250):pos.end()+360]
    print(' '.join(text.split()))
    for href in re.findall(r"""href\s*=\s*["']?([^"' >]+)""",text,re.I):
        link=urljoin(url,href).replace('http://research.nii.ac.jp','https://research.nii.ac.jp')
        if not link.startswith('https://research.nii.ac.jp/') or not link.lower().endswith('.pdf'):continue
        try:
            raw=urlopen(link,timeout=8).read()
            txt=subprocess.check_output(['pdftotext','-','-'],input=raw,stderr=subprocess.DEVNULL)
            if 'enumerating minimal explanations' in ' '.join(txt.decode().lower().split())[:300]:
                Path('/tmp/satoh-full.txt').write_bytes(txt)
                print(link,hashlib.sha256(raw).hexdigest())
        except Exception as e:print(str(e))
print('PASS' if Path('/tmp/satoh-full.txt').exists() else 'HOLD author index only')
