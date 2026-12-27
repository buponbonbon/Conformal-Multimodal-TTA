# RUN 273b Alternate open author or institutional copies. Validate extracted title before inclusion.
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import subprocess,hashlib
from pathlib import Path
urls=['https://www.csc.kth.se/~jakobn/publications/CertifyingParityReasoningEfficiently.pdf','https://jakobnordstrom.se/docs/publications/CertifyingParityReasoningEfficiently.pdf','https://www.nii.ac.jp/en/faculty/upload/uno_ksem06.pdf','https://research.nii.ac.jp/~uno/papers/0608KSEM.pdf','https://www.zib.de/userpage/pfetsch/Paper/MaxFS.pdf','https://opus4.kobv.de/opus4-zib/files/622/ZR-00-03.pdf','https://cdn.aaai.org/ojs/16494/16494-13-19988-1-2-20210518.pdf','https://www.jakobnordstrom.se/docs/publications/ParityReasoning.pdf']
def get(job):
    i,url=job
    try:
        raw=urlopen(url,timeout=10).read()
        text=subprocess.check_output(['pdftotext','-','-'],input=raw,stderr=subprocess.DEVNULL)
        Path('/tmp/alt%d.txt'%i).write_bytes(text)
        return url+' '+hashlib.sha256(raw).hexdigest()+' '+' '.join(text.decode().split())[:160]
    except Exception as e:return url+' '+str(e)
with ThreadPoolExecutor(6) as pool:
    for r in pool.map(get,enumerate(urls)):print(r)
print('Screen only. No priority inference')
