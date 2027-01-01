# RUN 530 Final V28 release with mandatory graph evidence and twelve replays.
# RUN 527 Final clean builds and all eleven checks.
# RUN 524 Clean build and exact V28 replay excluding wall times.
from pathlib import Path
import sys,zipfile,tempfile,subprocess,pandas as pd
out=Path('results/E'+sys.argv[1])
d=Path('results/E529')
def pdftext(p):return subprocess.check_output(['pdftotext',str(p),'-'])
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    with zipfile.ZipFile(d/'source.zip') as src:src.extractall(root)
    front=(root/'front.tex').read_text()
    n=len(front.split('begin{abstract}')[1].split(chr(92)+'end{abstract}')[0].split())
    assert n==175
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
        with zipfile.ZipFile('results/E519/evidence.zip') as old:
            for name in old.namelist():z.writestr(name,old.read(name))
        jobs=[('test','520',''),('scale','521','scale'),('external','522','external'),('gridcheck','522b',''),('transfer','522c','transfer'),('verify','522d',''),('stress','522e','sensitivity'),('hard','522f',''),('hold','525','fresh'),('paths','525b','paths'),('block','525c',''),('target','528','')]
        for file in sorted(Path('review').glob('*28.*')):
            if file.suffix in ('.json','.py') and file.stem not in ('release28','build28','finish28','mandatory28'):z.write(file,'checks/'+file.name)
        for script,run,name in jobs:
            if name:z.write('results/E'+run+'/'+name+'.csv')
        z.writestr('S21.txt','From the evidence root make results/Etest if absent. Run python checks/hold28.py test, python checks/paths28.py test then python checks/block28.py test and python checks/target28.py test in sequence. Budget about 665 MiB for public data downloaded and hash checked under fresh/ or use FRESH_CACHE. Compare fresh.csv to E525 and paths.csv to E525b. The last two scripts check 64000 subsets and 65408 games respectively.')
        z.writestr('S20.txt','Use Python 3.12 with NumPy and pandas. Run from evidence root. Create results/Etest. The public label-errors data are fetched and checked on first use. Set LABEL_CACHE to a local mirror if desired. Compare CSVs in results/Etest with the listed results (skip timing columns fast and slow).\n'+'\n'.join('python checks/'+s+'28.py test   # E'+k+' '+f for s,k,f in jobs))
    with zipfile.ZipFile(out/'evidence.zip') as z:z.extractall(root/'retest')
    import os
    from concurrent.futures import ThreadPoolExecutor
    wd=root/'retest'
    env=os.environ.copy()
    if Path('/tmp/l28').exists():env['LABEL_CACHE']='/tmp/l28'
    if Path('/tmp/fresh28').exists():env['FRESH_CACHE']='/tmp/fresh28'
    def verify(item):
        script,run,name=item
        dest=wd/'results'/('Eredo'+run)
        dest.mkdir()
        proc=subprocess.run([sys.executable,'checks/'+script+'28.py','redo'+run],cwd=wd,env=env,stdout=subprocess.PIPE,check=True,text=True)
        assert 'PASS' in proc.stdout
        if script in ('target','block'):
            assert proc.stdout==Path('results/E'+run+'/log.txt').read_text()
        if name:
            a=dest/(name+'.csv');b=Path('results/E'+run+'/'+name+'.csv')
            if name=='scale':
                assert pd.read_csv(a).iloc[:,:7].equals(pd.read_csv(b).iloc[:,:7])
            else:assert a.read_bytes()==b.read_bytes()
        return script
    if 'FRESH_CACHE' not in env:verify(jobs.pop(8))
    if 'LABEL_CACHE' not in env:verify(jobs.pop(4))
    with ThreadPoolExecutor(2) as pool:print(list(pool.map(verify,jobs)))
    with zipfile.ZipFile(out/'V28.zip','a',zipfile.ZIP_DEFLATED) as z:z.write(out/'evidence.zip','anonymous/evidence.zip')
    with zipfile.ZipFile(out/'Review.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in (root/'anonymous').iterdir():
            if p.is_file():z.write(p,p.name)
        z.write(out/'evidence.zip','evidence.zip')
    with zipfile.ZipFile(out/'Author.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in ['letter28.txt','title28.tex','V28.md']:z.write('review/'+f,f)
    print('PASS two clean builds,',n,'abstract words, 47 references, 11 embedded-font figures and offline replay')
