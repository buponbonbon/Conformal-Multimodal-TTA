# RUN 508 Final V24 source and verify both builds, game, targets and control results.
from pathlib import Path
import sys,zipfile,tempfile,subprocess,pandas as pd
out=Path('results/E'+sys.argv[1])
d=Path('results/E507')
def pdftext(p):return subprocess.check_output(['pdftotext',str(p),'-'])
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    with zipfile.ZipFile(d/'source.zip') as src:src.extractall(root)
    front=(root/'front.tex').read_text()
    n=len(front.split('begin{abstract}')[1].split(chr(92)+'end{abstract}')[0].split())
    assert n==len(Path("review/abstract24.txt").read_text().split())==163
    assert n<200 and front.count('\\sep')==4 and '\\author{' not in front
    assert (root/'questions.tex').read_text().count('item[')==6
    assert (root/'apa-refs.tex').read_text().count('hangindent')==41
    pics=list(root.glob('*.pdf'))
    assert len(pics)==10
    for p in pics:
        fonts=subprocess.check_output(['pdffonts',str(p)],text=True).splitlines()[2:]
        assert fonts and all(line.split()[-5]=='yes' for line in fonts)
    for name in ['main','supplementary']:
        subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=t,stdout=subprocess.DEVNULL,check=True)
        assert pdftext(root/(name+'.pdf'))==pdftext(d/(name+'.pdf'))
    with zipfile.ZipFile(out/'V24.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile('results/E504/V23.zip') as old:
            for f in old.namelist():
                if f.startswith('internal/') and f!='internal/review/GATES.md':z.writestr(f,old.read(f))
        for f in ['web.zip','audit.html','example.json']:
            z.write(Path('results/E501c' if f=='web.zip' else 'results/E503b')/f,'demo/'+f)
        for p in [*Path('review').glob('*24.*'),Path('review/GATES.md'),*Path('results').glob('E50[56]*/*')]:
            if 'internal/'+str(p) not in z.namelist():z.write(p,'internal/'+str(p))
        for p in [d/'main.pdf',d/'supplementary.pdf',d/'source.zip',root/'highlights.txt',*pics]:z.write(p,'anonymous/'+p.name)
    with zipfile.ZipFile(out/'V24.zip') as z:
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
    for script in ['game21','verify21','summary21']:
        subprocess.run([sys.executable,'review/'+script+'.py','replay'],cwd=base,check=True)
    for run,name in [('482','game'),('484','targets')]:
        assert (base/f'results/Ereplay/{name}.csv').read_bytes()==(base/f'results/E{run}/{name}.csv').read_bytes()
    a=pd.read_csv(base/'results/E487/control.csv')
    assert [(sum(a.bp>a[k]),sum(a.bp==a[k]),sum(a.bp<a[k]),sum(a.bp-a[k])) for k in ['AL','adjusted']]==[(222,220,2,637),(247,197,0,796)]
    for script in ['stats22','verify22']:
        subprocess.run([sys.executable,'review/'+script+'.py','replay'],cwd=base,check=True,stdout=subprocess.DEVNULL)
    assert (base/'results/Ereplay/summary.csv').read_bytes()==(base/'results/E491/summary.csv').read_bytes()
    table=(root/'supplementary.tex').read_text()
    for r in pd.read_csv(base/'results/E491/summary.csv').query('seed==2201').itertuples():
        assert f'{r.total} & {r.w}/{r.t}/{r.l} & {r.tw}/{r.tt}/{r.tl} & [{r.low:.3f},{r.high:.3f}] & {-r.worst}' in table
    for seed in ['496','498']:
        dest=base/('results/E'+seed+'redo')
        dest.mkdir()
        subprocess.run([sys.executable,'review/price23.py',seed+'redo'],cwd=base,check=True)
        assert (dest/'price.csv').read_bytes()==(base/('results/E'+seed+'/price.csv')).read_bytes()
        subprocess.run([sys.executable,'review/inverse23.py','497' if seed=='496' else '498b'],cwd=base,check=True)
    subprocess.run([sys.executable,'review/lower23.py','500'],cwd=base,check=True)
    subprocess.run([sys.executable,'review/proof24.py','506'],cwd=base,check=True)
    lines=(root/'highlights.txt').read_text().splitlines()
    assert len(lines)==5 and max(map(len,lines))<=85
    assert (root/'apa-refs.tex').read_text().count('url{')==41
    with zipfile.ZipFile(out/'evidence.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in ['E430/comparison.csv','E460/cells.csv','E400/corrections.csv','E436/cells.csv','E442/cells.csv','E491/summary.csv','E496/price.csv','E496/witness.json','E498/price.csv','E498/witness.json']:
            z.write('results/'+f,'results/'+f)
        for f in ['price23','inverse23','proof24']:
            z.write('review/'+f+'.py',f+'.py')
        z.writestr('README.txt','Python 3.12 with numpy, pandas, scipy. From this directory run python proof24.py then python inverse23.py 497 and python inverse23.py 498b. To regenerate panels, create results/E496redo and results/E498redo then run python price23.py 496redo and python price23.py 498redo. Compare the resulting price.csv files to E496 and E498. The first example in E496/witness.json is described in S14. E430 contains the archive bounds, E460 the selected reference comparison, E400 the correction counts, E436 and E442 the transfer results, E491 the order contrasts. Only derived counts and synthetic examples are included.')
    with zipfile.ZipFile(out/'Review.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in (root/'anonymous').iterdir():
            if p.is_file():z.write(p,p.name)
        z.write(out/'evidence.zip','evidence.zip')
    with zipfile.ZipFile(out/'Author.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in ['letter24.txt','title24.tex','V24.md']:z.write('review/'+f,f)
    print('PASS two clean builds,',n,'abstract words, 41 references, 10 embedded-font figures and offline replay')
