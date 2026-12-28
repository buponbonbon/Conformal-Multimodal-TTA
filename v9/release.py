# RUN 398 Review bundle. Rebuild the supplied ZIP without repository inputs, compare extracted text, validate example and hashes.
import tempfile,zipfile,subprocess as sp,json,sys,csv,hashlib
from pathlib import Path
from planner import solve
out=Path('results/E'+sys.argv[1])
paper=Path('results/E397')
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(paper/'source.zip') as archive:archive.extractall(tmp)
    sp.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=tmp,stdout=sp.DEVNULL,check=True)
    def text(path):return sp.check_output(['pdftotext',str(path),'-'])
    assert text(Path(tmp)/'main.pdf')==text(paper/'main.pdf')
p=json.loads(Path('v9/example.json').read_text())
f=solve(p)
assert [f[k][21][0] for k in ['buy','review','joint']]==[0,0,2]
assert f['fixed'][21]==f['adaptive'][21]==0
specs=Path('v9/transfer.py').read_text().split('"""')[1].strip().splitlines()
hashes=dict(t.split() for t in Path('results/E391b/log.txt').read_text().splitlines() if t.startswith('wooldridge/'))
with (out/'sources.csv').open('w') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['table','target','excluded','sha256'])
    for spec in specs:
        name,t,drop=spec.split()
        if name in hashes:w.writerow([name,t,drop,hashes[name]])
assert len(hashes)==12 and all(len(x)==64 for x in hashes.values())
files=[paper/'main.pdf',paper/'source.zip',out/'sources.csv',Path('v9/paper/highlights.txt'),Path('v9/GATES.md'),Path('v9/example.json')]
files+=[Path('results/'+s) for s in ['E377/graphical-abstract.pdf','E384/paired.csv','E385/paired.csv','E386/trees.json','E391b/sources.csv','E391b/blind.csv','E392b/bounds.csv','E395/paired.csv','E396/log.txt']]
with zipfile.ZipFile(out/'review.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for path in files:z.write(path)
    z.writestr('SHA256SUMS',''.join(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path)+'\n' for path in files))
with zipfile.ZipFile(out/'review.zip') as z:
    assert z.testzip() is None
    for entry in z.read('SHA256SUMS').decode().splitlines():
        h,path=entry.split('  ')
        assert hashlib.sha256(z.read(path)).hexdigest()==h
print('PASS standalone LaTeX text identical, example verified, 12 source hashes and',len(files),'review files')
