"""Post hoc control. Each design partitions the same 25 directed edges."""
from prelabel import contrasts,solve
import numpy as np, json, csv, hashlib, time
from pathlib import Path
out=Path('results/E209')
with (out/'screen.csv').open('w') as f,(out/'proof.jsonl').open('w') as file:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('source pairs n single shared proposed seconds block'.split())
 paths=sorted(Path('/tmp/transfer205').glob('*.npz'))
 assert len(paths)==5
 for path in paths:
    S=np.load(path)['S']
    for mode in ['star','matching']:
        for j in range(5):
            pairs=[(2*i+1,2*((j+(i if mode=='matching' else 0))%5)) for i in range(5)]
            start=time.perf_counter()
            d=contrasts(S,pairs)
            result,proof=solve(d)
            file.write(json.dumps(dict(name=path.stem,n=512,pairs=pairs,hash=hashlib.sha256(d.tobytes()).hexdigest(),proof=proof,result=result))+'\n');file.flush()
            w.writerow([path.stem,mode,512,*result,round(time.perf_counter()-start,4),j]);f.flush()
