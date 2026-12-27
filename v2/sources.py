import hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

def fetch(line):
    path,_,expected,*_ = line.split()
    target = Path('/tmp/bench243') / Path(path).name
    target.parent.mkdir(exist_ok=True)
    for suffix in ('','?download=true'):
        try:
            with urlopen('https://huggingface.co/datasets/inria-soda/tabular-benchmark/resolve/main/'+path+suffix,timeout=35) as r:
                raw = r.read()
            if hashlib.sha256(raw).hexdigest()!=expected:
                raise ValueError('hash mismatch')
            target.write_bytes(raw)
            return path+' OK'
        except Exception as e:
            error = str(e)
    return path+' '+error

if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool:
        results=list(pool.map(fetch,[s for s in Path('results/E243/files.txt').read_text().splitlines() if '.csv ' in s]))
    print(*results,sep='\n')
    n=sum(s.endswith(' OK') for s in results)
    print('Verified sources',n,'of 18', 'PASS' if n==18 else 'PARTIAL')
