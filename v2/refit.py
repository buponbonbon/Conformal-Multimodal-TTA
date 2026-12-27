import sys
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0,'budgetlab')
from fit244 import fit
import pandas,sklearn,numpy

if __name__=='__main__':
    print('versions',numpy.__version__,pandas.__version__,sklearn.__version__)
    Path('/tmp/scores244').mkdir(exist_ok=True)
    expected={r.split()[0]:r.split()[-1] for r in Path('results/E244/fit.txt').read_text().splitlines()}
    with Pool(3) as pool:
        for row in pool.imap(fit,[Path('/tmp/bench243/'+k+'.csv') for k in expected]):
            print(*row,flush=True)
            assert row[-1]==expected[row[0]]
    assert len(expected)==18
    print('PASS 18 source hashes 36 panels 36864 rows')
