# RUN 480 Verify corrected parser against plain text after E479 used the previously loaded parser.
# RUN 479 Count abstract body only, excluding trailing LaTeX delimiter, repeat release verification.
# RUN 478 Portable source rebuild, font and numeric checks from package.
from pathlib import Path
import sys,zipfile,tempfile,subprocess,pandas as pd
out=Path('results/E'+sys.argv[1])
d=Path('results/E477')
def pdftext(p):return subprocess.check_output(['pdftotext',str(p),'-'])
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    with zipfile.ZipFile(d/'source.zip') as src:src.extractall(root)
    front=(root/'front.tex').read_text()
    n=len(front.split('begin{abstract}')[1].split(chr(92)+'end{abstract}')[0].split())
    assert n==len(Path("review/abstract20.txt").read_text().split())==163
    assert n<200 and front.count('\\sep')==4 and '\\author{' not in front
    assert (root/'questions.tex').read_text().count('item[')==5
    assert (root/'apa-refs.tex').read_text().count('hangindent')==35
    pics=list(root.glob('*.pdf'))
    assert len(pics)==10
    for p in pics:
        fonts=subprocess.check_output(['pdffonts',str(p)],text=True).splitlines()[2:]
        assert fonts and all(line.split()[-5]=='yes' for line in fonts)
    for name in ['main','supplementary']:
        subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=t,stdout=subprocess.DEVNULL,check=True)
        assert pdftext(root/(name+'.pdf'))==pdftext(d/(name+'.pdf'))
    with zipfile.ZipFile(out/'V20.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile('results/E473/V19.zip') as old:
            for f in old.namelist():
                if f.startswith(('internal/','author-only/')) and f!='internal/review/GATES.md':z.writestr(f,old.read(f))
        for p in [*Path('review').glob('*20.*'),Path('review/GATES.md'),*Path('results/E474').glob('*'),*Path('results/E475').glob('*')]:
            if 'internal/'+str(p) not in z.namelist():z.write(p,'internal/'+str(p))
        for p in [d/'main.pdf',d/'supplementary.pdf',d/'source.zip',root/'highlights.txt',*pics]:z.write(p,'anonymous/'+p.name)
    with zipfile.ZipFile(out/'V20.zip') as z:
        assert z.testzip() is None
        z.extractall(t)
    base=root/'internal'
    (base/'results/Ereplay').mkdir()
    for f in ['check19','stats19','hidden19']:
        subprocess.run([sys.executable,'review/'+f+'.py','replay'],cwd=base,check=True,stdout=subprocess.DEVNULL)
    for p in Path('results/E467').glob('*.csv'):assert p.read_bytes()==(base/'results/Ereplay'/p.name).read_bytes()
    x=pd.read_csv(base/'results/E470/cells.csv')
    v=x.base-x.pf
    assert (v==x.gained-x.lost).all() and (len(v),sum(v>0),sum(v==0),sum(x.lost>0),sum(v))==(1332,62,1270,5,64)
    assert abs((x.base_ms/x.pf_ms).median()-1.44)<.005
    for script,run,name in [('new20','474','cells'),('oracle20','475','checks')]:
        subprocess.run([sys.executable,'review/'+script+'.py','replay'],cwd=base,check=True)
        assert (base/f'results/Ereplay/{name}.csv').read_bytes()==(base/f'results/E{run}/{name}.csv').read_bytes()
    print('PASS two clean builds,',n,'abstract words, 35 references, 10 embedded-font figures and offline replay')
