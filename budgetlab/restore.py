from rebuild import panel,np,Path,json
from concurrent.futures import ThreadPoolExecutor
def restore(f):
    k=f.stem
    try:
        s,h=panel(k)
        assert h==json.loads(f.read_text())['raw'] and np.array_equal(s,np.load('/tmp/nat_'+k+'.npy'))
        print(k,'verified',flush=True)
    except Exception as e:print(k,str(e)[:80],flush=True)
with ThreadPoolExecutor(3) as pool:list(pool.map(restore,Path('results').glob('E21[45]/*.json')))
