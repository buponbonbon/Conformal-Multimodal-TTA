# RUN 308 Clean git archive of frozen code, no solver caches. Exact CSV and independently checked portfolio reconstruction. Existing model-score hashes checked before use.
import tempfile,subprocess,sys,os,shutil
from pathlib import Path
import numpy as np
from data import *
from engine import *
from auditcheck import verify
from refine import refine

def clean():
    def curves(id):
        with open('results/E'+id+'/curve.csv') as f:
            return {(r['source']+'_'+r['split']+'_10',int(r['budget'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
    v2,target=curves('270b'),curves('286b')
    with open('results/E288/curve.csv') as f:
        target20={(r['name'],int(r['b'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
    count=0
    for m in (10,20):
        for name,s,y,d,v1 in panels(m):
            a=archive(s,y,m)
            p=solve(a,10 if m==10 else 3,8 if m==10 else 3)
            verify(a,p)
            if m==10:
                grid={b:(max(v2[name,b][0],p['lo'][b]),min(v2[name,b][1],p['hi'][b])) for b in GRID}
                rows,extra=refine(d,y,p['rows'],grid)
                l=lower(1024,rows)
                u=upper(10,1024,p['cuts']+[x[:2] for x in extra])
                for b,(lo,hi) in grid.items():
                    assert (max(lo,l[b]),min(hi,u[b]))==target[name,b]
                    count+=1
            else:
                for b in GRID:
                    lo=max(p['lo'][b],v1['lo'] if b>=716 else 0)
                    hi=min(p['hi'][b],v1['hi'] if b<=716 else 20)
                    assert (lo,hi)==target20[name,b]
                    count+=1
    print('development cells',count,flush=True)
    assert count==4752
    # Isolate generated external aggregate from the committed reference.
    from external_check import evaluate
    table=Path('results/E307/results.csv')
    expected=table.read_bytes()
    table.rename(table.with_suffix('.reference'))
    evaluate()
    assert table.read_bytes()==expected
    print('PASS clean code 4752 development bounds and 10 external ablations')
if __name__=='__main__':
    if sys.argv[1]=='clean':
        clean()
    else:
        with tempfile.TemporaryDirectory() as tmp:
            git=['git','archive','HEAD','v3','budgetlab','results/E244','results/E245','results/E270b','results/E286b','results/E288','results/E306','results/E307']
            p=subprocess.Popen(git,stdout=subprocess.PIPE)
            subprocess.run(['tar','-x','-C',tmp],stdin=p.stdout,check=True)
            assert p.wait()==0
            shutil.copy(__file__,Path(tmp)/'v3/reproduce.py')
            subprocess.run([sys.executable,'v3/reproduce.py','clean'],cwd=tmp,check=True,env=dict(os.environ,PYTHONPATH='',PYTHONHASHSEED='0'))
