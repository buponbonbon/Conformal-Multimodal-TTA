# RUN 378 Compile V7 paper and check eight citations, highlights and layout.


import re,shutil,tempfile,subprocess
from pathlib import Path
def build(out):
    with tempfile.TemporaryDirectory() as folder:
        d=Path(folder)
        for f in Path('eswa-paper').iterdir():
            if f.suffix in ('.tex','.pdf','.bib') and f.name!='main.pdf':shutil.copy(f,d)
        for f in Path('v3/paper').glob('*'):shutil.copy(f,d)
        for f in Path('v4/paper').glob('*'):shutil.copy(f,d)
        for f in Path("v5/paper").glob("*"):shutil.copy(f,d)
        for f in Path("v6/paper").glob("*"):shutil.copy(f,d)
        for f in Path("v7/paper").glob("*"):shutil.copy(f,d)
        for f in Path("results/E377").glob("*.pdf"):shutil.copy(f,d)
        assert all(len(x)<=85 for x in (d/"highlights.txt").read_text().splitlines())
        p=subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if p.returncode:raise RuntimeError(p.stdout.decode(errors='replace')[-900:])
        log=(d/'main.log').read_text()
        assert 'undefined citations' not in log and 'undefined references' not in log
        keys=re.findall(r'\\bibitem.*?\{([a-zA-Z0-9_-]+)\}\s*$',(d/'main.bbl').read_text(),re.M)
        text=(d/'main.bbl').read_text()
        for key in 'mann hanley delong kossen21a activelab7 clean7 satohUno2006 lamalfa6 audemard6'.split():
            assert text.count('{'+key+'}')==1,key
        print('Overfull lines',log.count('Overfull'))
        assert not log.count('Overfull')
        assert b'Three public examples' in subprocess.check_output(['pdftotext','main.pdf','-'],cwd=d)
        shutil.copy(d/'main.pdf',out/'main.pdf')
        print('PASS nine citations. Bibliography items',text.count('\\bibitem'))
if __name__=='__main__':build(Path("results/E"+__import__("sys").argv[1]))
