from prelabel import *
import sys,time,signal,csv,json,hashlib
from pathlib import Path
def timeout(*args):raise TimeoutError
signal.signal(signal.SIGALRM,timeout)
out=Path('results/E'+sys.argv[1])
with (out/'screen.csv').open('w') as f,(out/'proof.jsonl').open('w') as file:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('source pairs n single shared proposed seconds'.split())
 for n in [2048,1024,512,256]:
    for mode in ['star','matching']:
        pairs=[(i+1,0) for i in range(5)] if mode=='star' else [(2*i,2*i+1) for i in range(5)]
        for path in sorted(Path('/tmp/trajectories194').glob('*.npz')):
            S=np.load(path)['S'][-1,:,:n]
            start=time.perf_counter();signal.alarm(60)
            try:
                d=contrasts(S,pairs)
                result,proof=solve(d)
                file.write(json.dumps(dict(name=path.stem,n=n,pairs=pairs,hash=hashlib.sha256(d.tobytes()).hexdigest(),proof=proof,result=result))+'\n');file.flush()
            except TimeoutError:result=['timeout']*3
            finally:signal.alarm(0)
            w.writerow([path.stem,mode,n,*result,round(time.perf_counter()-start,4)]);f.flush()
