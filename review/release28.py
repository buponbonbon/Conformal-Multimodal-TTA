# RUN 533b Restore separate internal and evidence archive creation before reading back.
# RUN 533 Rebuild both documents and verify unchanged evidence plus balanced replay.
# RUN 530 Final V28 release with mandatory graph evidence and twelve replays.
# RUN 527 Final clean builds and all eleven checks.
# RUN 524 Clean build and exact V28 replay excluding wall times.
from pathlib import Path
import sys,zipfile,tempfile,subprocess,pandas as pd
out=Path('results/E'+sys.argv[1])
d=Path('results/E532')
def pdftext(p):return subprocess.check_output(['pdftotext',str(p),'-'])
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    with zipfile.ZipFile(d/'source.zip') as src:src.extractall(root)
    front=(root/'front.tex').read_text()
    n=len(front.split('begin{abstract}')[1].split(chr(92)+'end{abstract}')[0].split())
    assert n==178
    assert n<200 and front.count('\\sep')==4 and '\\author{' not in front
    assert (root/'questions.tex').read_text().count('item[')==6
    assert (root/'apa-refs.tex').read_text().count('hangindent')==47
    pics=list(root.glob('*.pdf'))
    assert len(pics)==11
    for p in pics:
        fonts=subprocess.check_output(['pdffonts',str(p)],text=True).splitlines()[2:]
        assert fonts and all(line.split()[-5]=='yes' for line in fonts)
    for name in ['main','supplementary']:
        subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=t,stdout=subprocess.DEVNULL,check=True)
        assert pdftext(root/(name+'.pdf'))==pdftext(d/(name+'.pdf'))
    with zipfile.ZipFile(out/'V28.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile('results/E519/V27.zip') as old:
            for f in old.namelist():
                if f.startswith('internal/') and f!='internal/review/GATES.md':z.writestr(f,old.read(f))
        for f in ['web.zip','audit.html','example.json']:
            z.write(Path('results/E501c' if f=='web.zip' else 'results/E503b')/f,'demo/'+f)
        for p in [*Path('review').glob('*28.*'),Path('review/GATES.md'),*Path('results').glob('E52[125]*/*.csv')]:
            if 'internal/'+str(p) not in z.namelist():z.write(p,'internal/'+str(p))
        for p in [d/'main.pdf',d/'supplementary.pdf',d/'source.zip',root/'highlights.txt',*pics]:z.write(p,'anonymous/'+p.name)
    with zipfile.ZipFile(out/'V28.zip') as z:
        assert z.testzip() is None
        z.extractall(t)
    lines=(root/'highlights.txt').read_text().splitlines()
    assert len(lines)==5 and max(map(len,lines))<=85
    assert (root/'apa-refs.tex').read_text().count('url{')==47
    with zipfile.ZipFile(out/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile('results/E530/evidence.zip') as old:
            for name in old.namelist():z.writestr(name,old.read(name))
        z.write('review/balanced28.py','checks/balanced28.py')
        z.writestr('Balanced.txt','Supplement S21. Run python checks/balanced28.py with NumPy. Expect 3102506 mask and 42 direct checks.')
    with zipfile.ZipFile(out/'evidence.zip') as z,zipfile.ZipFile('results/E530/evidence.zip') as old:
        assert z.testzip() is None
        assert all(z.read(name)==old.read(name) for name in old.namelist())
        z.extractall(root/'retest')
    report=subprocess.check_output([sys.executable,'checks/balanced28.py'],cwd=root/'retest',text=True)
    assert report==Path('results/E531/log.txt').read_text()
    print(report.splitlines()[-1])
    with zipfile.ZipFile(out/'V28.zip','a',zipfile.ZIP_DEFLATED) as z:z.write(out/'evidence.zip','anonymous/evidence.zip')
    with zipfile.ZipFile(out/'Review.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in (root/'anonymous').iterdir():
            if p.is_file():z.write(p,p.name)
        z.write(out/'evidence.zip','evidence.zip')
    with zipfile.ZipFile(out/'Author.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in ['letter28.txt','title28.tex','V28.md']:z.write('review/'+f,f)
    print('PASS two clean builds,',n,'abstract words, 47 references, 11 embedded-font figures and offline replay')
