# RUN 537 Rebuild both TikZ figures in neutral gray and verify RGB channels and unchanged manuscript text.
# RUN 536 Compile TikZ diagrams and check manuscript layout and embedded fonts.
from pathlib import Path
import subprocess as sp,sys,tempfile,zipfile,shutil
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as t:
 d=Path(t)
 with zipfile.ZipFile('results/E534c/source.zip') as z:z.extractall(t)
 (d/'drawings.py').unlink()
 for p in Path('review/tikz').glob('*.tex'):shutil.copy(p,d)
 for n in ['pipeline','system','main']:
    r=sp.run(['latexmk','-pdf','-g','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=t,capture_output=True)
    log=(d/(n+'.log')).read_text()
    if r.returncode:raise ValueError(log[-1800:])
    assert 'Overfull' not in log and 'undefined references' not in log
    p=d/(n+'.pdf')
    shutil.copy(p,o)
    if n!='main':
        assert all(x.split()[-5]=='yes' for x in sp.check_output(['pdffonts',p],text=True).splitlines()[2:])
    print(n,len(sp.check_output(['pdftotext',p,'-']).split(b'\x0c'))-1)
    if n=='system':
        with zipfile.ZipFile(o/'source.zip','w',8) as z:
            for f in d.iterdir():
                if f.suffix in {'.tex','.txt','.pdf','.cls','.sty','.bib','.bst','.py'}:z.write(f,f.name)
 with zipfile.ZipFile('results/E535/Review.zip') as old,zipfile.ZipFile(o/'Review.zip','w',8) as z:
    for f in old.namelist():z.writestr(f,(o/f).read_bytes() if (o/f).is_file() else old.read(f))
 print('PASS TikZ figures and main build')
import fitz
for n in ['pipeline','system']:
 with fitz.open(o/(n+'.pdf')) as doc:
    rgb=doc[0].get_pixmap().samples
    assert rgb[::3]==rgb[1::3]==rgb[2::3]
assert sp.check_output(['pdftotext',o/'main.pdf','-'])==sp.check_output(['pdftotext','results/E536/main.pdf','-'])
print('PASS grayscale TikZ, identical manuscript text')
