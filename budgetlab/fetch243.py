import urllib.request as u,hashlib,concurrent.futures as cf
from pathlib import Path
paths={Path(k).stem:k for k in Path('results/E242/tasks.txt').read_text().splitlines()}
def get(item):
 k,path=item
 if k=='MagicTelescope':return 'Magic excluded'
 try:
    raw=u.urlopen('https://huggingface.co/datasets/inria-soda/tabular-benchmark/resolve/main/'+path,timeout=40).read()
    Path('/tmp/bench243').mkdir(exist_ok=True)
    Path('/tmp/bench243/'+k+'.csv').write_bytes(raw)
    return ' '.join([path,str(raw.count(b'\n')),hashlib.sha256(raw).hexdigest(),raw.splitlines()[0][-40:].decode()])
 except Exception as e:return k+' '+str(e)
with cf.ThreadPoolExecutor(6) as pool:
 for line in pool.map(get,paths.items()):print(line,flush=True)
