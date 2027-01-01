# RUN 546 Extract anonymous evidence and replay all new numerical checks from hash-matched score caches.
from pathlib import Path
import sys,tempfile,zipfile,subprocess as sp
out=Path('results/E'+sys.argv[1])
zout=out/'evidence.zip'
zout.write_bytes(zipfile.ZipFile('results/E540/Review.zip').read('evidence.zip'))
with zipfile.ZipFile(zout,'a',8) as z:
 for name in ('v10/improve9lib.py v8/nested.py v8/upper.py v8/bounds.cpp v8/independent.py budgetlab/portfolio.py budgetlab/prelabel.py budgetlab/fetch243.py budgetlab/fit244.py results/E242/tasks.txt results/E243/files.txt results/E243/versions.txt results/E244/fit.txt results/E430/comparison.csv results/E432/targets.csv results/E460/cells.csv results/E470/cells.csv results/E512c/guard.csv').split()+['review/'+k+'30.py' for k in 'search check field risk matched inverse visual'.split()]:
    z.write(name,'v30/'+name)
 for k in '541 542 543 544 544b 544c'.split():
    for f in Path('results/E'+k).iterdir():z.write(f,'v30/'+str(f))
 s=Path('v3/data.py').read_text().split('def blocked')[0]
 s=s.replace('from checkproof import check','').replace('from envelope import sandwich','')
 s=s[:s.index('            obj=')]+'            assert not hard\n            obj=None\n'+s[s.index('            sl='):]
 z.writestr('v30/v3/data.py',s)
 z.write('review/replay30.txt','v30/README.txt')
with tempfile.TemporaryDirectory() as tmp:
 zipfile.ZipFile(zout).extractall(tmp)
 d=Path(tmp)/'v30'
 for script,k,name in [('inverse','544b','targets'),('matched','544c','field'),('field','543','field'),('risk','542',None),('visual',None,None),('check','544',None)]:
    folder=d/'results'/('Etest'+script)
    folder.mkdir()
    r=sp.check_output([sys.executable,'review/'+script+'30.py','test'+script],cwd=d,text=True)
    if name:assert (folder/(name+'.csv')).read_bytes()==(d/f'results/E{k}/{name}.csv').read_bytes()
    if script=='risk':assert r==(d/'results/E542/log.txt').read_text()
    if script=='visual':assert all((d/f).exists() for f in ['outcomes.pdf','risk.pdf'])
    if script=='check':assert 'dual rejections 80329 closed 2384 gap 2540' in r
    print(script,'OK')
print('PASS archive extraction, 3 exact CSV replays, graph games, plots and 80329 dual checks from cached scores')
