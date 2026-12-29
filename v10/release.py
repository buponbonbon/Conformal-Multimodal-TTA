# RUN 407 Rebuild standalone paper and audit five result tables, primary and exploratory splits. Bundle sources, hashes and data.
from pathlib import Path
import tempfile,zipfile,subprocess as sp,sys,pandas as pd,hashlib
out=Path('results/E'+sys.argv[1])
paper=Path('results/E406')
with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(paper/'source.zip') as z:z.extractall(tmp)
    sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode','main.tex'],cwd=tmp,stdout=sp.DEVNULL,check=True)
    def read(p):return sp.check_output(['pdftotext',str(p),'-'])
    assert read(Path(tmp)/'main.pdf')==read(paper/'main.pdf')
def data(i,name):return pd.read_csv('results/E'+str(i)+'/'+name+'.csv')
a=data(399,'exchange')
assert len(a)==384 and a[a.cost>=0].groupby('pass').size().tolist()==[61,33]
b=data(400,'corrections')
assert b.sum()[['renewals','conditioned','lost','reversed']].tolist()==[52224,26112,11344,656]
assert b[b.r==1].reversed.sum()==0
c=data(401,'union').iloc[:-2]
assert len(c)==1908 and (c.adaptive>c.static).sum()==2
for i,v in [(402,[3,0,0,0]),(404,[39,29,23,26])]:
    x=data(i,'controls')
    assert x.sum()[['minimax','greedy','voi','entropy']].tolist()==v
e=data(403,'latency')
assert len(e)==204 and e.cached_ms.median()/e.rebuilt_ms.median()<.7
z=data(405,'replan')
assert (z.old>z.new).sum()==548 and (z.old<z.new).sum()==435
files=[p for i in range(399,407) for p in Path('results/E'+str(i)).glob('*') if p.is_file()]
files+=list(Path('v10').glob('*.py'))+[Path('v10/README.md'),Path('v10/GATES.md'),Path('results/E398/sources.csv'),Path('results/E395/paired.csv'),Path('results/E392b/bounds.csv'),Path('results/E386/trees.json'),Path('results/E384/paired.csv')]
with zipfile.ZipFile(out/'review.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in files:z.write(f)
    z.writestr('SHA256SUMS',''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f)+'\n' for f in files))
with zipfile.ZipFile(out/'review.zip') as z:assert z.testzip() is None
print('PASS independent paper rebuild, A-E totals and archive',len(files),'files')
