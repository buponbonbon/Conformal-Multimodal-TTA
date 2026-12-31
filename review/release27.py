# RUN 519 Clean builds and standalone replay of all four V27 result tables.
from pathlib import Path
import sys,zipfile,tempfile,subprocess,pandas as pd
out=Path('results/E'+sys.argv[1])
d=Path('results/E518')
def pdftext(p):return subprocess.check_output(['pdftotext',str(p),'-'])
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    with zipfile.ZipFile(d/'source.zip') as src:src.extractall(root)
    front=(root/'front.tex').read_text()
    n=len(front.split('begin{abstract}')[1].split(chr(92)+'end{abstract}')[0].split())
    assert n==189
    assert n<200 and front.count('\\sep')==4 and '\\author{' not in front
    assert (root/'questions.tex').read_text().count('item[')==6
    assert (root/'apa-refs.tex').read_text().count('hangindent')==45
    pics=list(root.glob('*.pdf'))
    assert len(pics)==11
    for p in pics:
        fonts=subprocess.check_output(['pdffonts',str(p)],text=True).splitlines()[2:]
        assert fonts and all(line.split()[-5]=='yes' for line in fonts)
    for name in ['main','supplementary']:
        subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=t,stdout=subprocess.DEVNULL,check=True)
        assert pdftext(root/(name+'.pdf'))==pdftext(d/(name+'.pdf'))
    with zipfile.ZipFile(out/'V27.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile('results/E515/V26.zip') as old:
            for f in old.namelist():
                if f.startswith('internal/') and f!='internal/review/GATES.md':z.writestr(f,old.read(f))
        for f in ['web.zip','audit.html','example.json']:
            z.write(Path('results/E501c' if f=='web.zip' else 'results/E503b')/f,'demo/'+f)
        for p in [*Path('review').glob('*27.*'),Path('review/GATES.md'),*Path('results').glob('E51[67]*/*.csv')]:
            if 'internal/'+str(p) not in z.namelist():z.write(p,'internal/'+str(p))
        for p in [d/'main.pdf',d/'supplementary.pdf',d/'source.zip',root/'highlights.txt',*pics]:z.write(p,'anonymous/'+p.name)
    with zipfile.ZipFile(out/'V27.zip') as z:
        assert z.testzip() is None
        z.extractall(t)
    lines=(root/'highlights.txt').read_text().splitlines()
    assert len(lines)==5 and max(map(len,lines))<=85
    assert (root/'apa-refs.tex').read_text().count('url{')==45
    with zipfile.ZipFile(out/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in ['E512c/guard.csv','E509c/repeat.csv','E470/cells.csv','E481b/cells.csv','E430/comparison.csv','E460/cells.csv','E400/corrections.csv','E436/cells.csv','E442/cells.csv','E491/summary.csv','E496/price.csv','E496/witness.json','E498/price.csv','E498/witness.json']:
            z.write('results/'+f,'results/'+f)
        for f in ['price23','inverse23','proof24']:
            z.write('review/'+f+'.py',f+'.py')
        z.writestr('README.txt','Python 3.12 with numpy, pandas, scipy. From this directory run python proof24.py then python inverse23.py 497 and python inverse23.py 498b. To regenerate panels, create results/E496redo and results/E498redo then run python price23.py 496redo and python price23.py 498redo. Compare the resulting price.csv files to E496 and E498. The first example in E496/witness.json is described in S14. E430 contains the archive bounds, E460 the selected reference comparison, E400 the correction counts, E436 and E442 the transfer results, E491 the order contrasts. Only derived counts and synthetic examples are included.')
        import ast
        def take(file,keys):
            src=Path(file).read_text()
            return '\n'.join(ast.get_source_segment(src,node) for node in ast.parse(src).body if getattr(node,'name',None) in keys)+'\n'
        program='import numpy as np, pandas as pd, urllib.request, hashlib, sys\nfrom pathlib import Path\nfrom nested import compile_scan\nfrom independent import bounds\nscan=compile_scan()\n'
        for file,keys in [('budgetlab/prelabel.py',['ranks','contrasts']),('v8/blind.py',['rank']),('review/safe18.py',['value','Audit']),('review/ab18.py',['Tail']),('review/strong18.py',['Strong'])]:
            program+=take(file,keys)
        program+="p=Path('cifar10h-raw.zip')\n"+Path('review/repeat25.py').read_text().split("p=Path('/tmp/ch.zip')\n")[1].replace("'results/E'+sys.argv[1]+'/repeat.csv'","'repeat.csv'")
        z.writestr('repeat/replay.py',program)
        guard=Path('review/guard26.py').read_text().split('from itertools import combinations')[1]
        guard=program.split("p=Path('cifar10h-raw.zip')")[0]+'from itertools import combinations\n'+guard
        guard=guard.replace('/tmp/ch.zip','cifar10h-raw.zip').replace('results/E509c/repeat.csv','repeat.csv').replace("'results/E'+sys.argv[1]+'/guard.csv'","'guard.csv'")
        z.writestr('repeat/guard26.py',guard)
        cases=[('joint27','516','joint'),('order27','517b','order'),('deadline27','517','deadline'),('repeat27','517c','deadline')]
        for script,run,name in cases:
            z.write('results/E'+run+'/'+name+'.csv')
            code=Path('review/'+script+'.py').read_text()
            if name=='deadline':
                code=program.split("p=Path('cifar10h-raw.zip')")[0]+'class Trace'+code.split('class Trace')[1]
                code=code.replace('/tmp/ch.zip','repeat/cifar10h-raw.zip')
                code="import sys\nsys.path.insert(0,'repeat')\n"+code
            z.writestr(script+'.py',code)
        z.writestr('S19.txt','Use Python 3.12, NumPy, pandas, g++ on Linux. Run python replay.py inside repeat first to cache the raw zip. From the evidence root create results/Etest and run python joint27.py test then compare results/Etest/joint.csv with results/E516/joint.csv. Repeat for order27 (E517b/order.csv), deadline27 (E517/deadline.csv) and repeat27 (E517c/deadline.csv). Compare before the next run overwrites deadline.csv. Inputs for controls are the archived CSVs.')
        z.writestr('repeat/S18.txt','After replay.py run python guard26.py here and compare guard.csv with ../results/E512c/guard.csv. p b g are counts after updating the reference, B+ and guarded variant. Suffix c denotes changes and t denotes milliseconds.')
        for name in ['nested.py','bounds.cpp','independent.py']:z.write('v8/'+name,'repeat/'+name)
        z.writestr('repeat/README.txt','Run python replay.py here with Python 3.12, NumPy, pandas and g++ on Linux. The public CIFAR-10H zip is downloaded if absent and its SHA256 checked. Compare repeat.csv with ../results/E509c/repeat.csv. pf and bp are terminal counts. For p (reference) and b (B+), suffix r counts reviewed rows, d counts binary disagreements there, c is reference-class compatibility with both error caps. m is the scale in S17.')
    with zipfile.ZipFile(out/'evidence.zip') as z:z.extractall(root/'retest')
    wd=root/'retest/repeat'
    import shutil
    if Path('/tmp/ch.zip').exists():shutil.copy('/tmp/ch.zip',wd/'cifar10h-raw.zip')
    for f in ['nested.py','bounds.cpp','independent.py']:
        assert (wd/f).exists()
    from concurrent.futures import ThreadPoolExecutor
    def verify(item):
        script,run,name=item
        dest=wd.parent/'results'/('Etest'+run)
        dest.mkdir()
        subprocess.run([sys.executable,script+'.py','test'+run],cwd=wd.parent,check=True,stdout=subprocess.DEVNULL)
        assert (dest/(name+'.csv')).read_bytes()==Path('results/E'+run+'/'+name+'.csv').read_bytes()
        return script
    with ThreadPoolExecutor(4) as pool:print(list(pool.map(verify,cases)))
    with zipfile.ZipFile(out/'V27.zip','a',zipfile.ZIP_DEFLATED) as z:z.write(out/'evidence.zip','anonymous/evidence.zip')
    with zipfile.ZipFile(out/'Review.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in (root/'anonymous').iterdir():
            if p.is_file():z.write(p,p.name)
        z.write(out/'evidence.zip','evidence.zip')
    with zipfile.ZipFile(out/'Author.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in ['letter27.txt','title27.tex','V27.md']:z.write('review/'+f,f)
    print('PASS two clean builds,',n,'abstract words, 45 references, 11 embedded-font figures and offline replay')
