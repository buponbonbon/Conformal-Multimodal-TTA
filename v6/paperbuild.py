# RUN 367 Rebuild manuscript with E365b and E366 transfer test. Require all citations, no overfull lines and transfer section present.
# RUN 363 Compile v6 manuscript with secant proof, follow-up and separate LP validation. Require fourteen reference keys and resolved citations.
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
        p=subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if p.returncode:raise RuntimeError(p.stdout.decode(errors='replace')[-900:])
        log=(d/'main.log').read_text()
        assert 'undefined citations' not in log and 'undefined references' not in log
        keys=re.findall(r'\\bibitem.*?\{([a-zA-Z0-9_-]+)\}\s*$',(d/'main.bbl').read_text(),re.M)
        text=(d/'main.bbl').read_text()
        for key in ['kub','iis','proof','kossen21a','asrBench','satohUno2006','vipr5','mc5','boyd5','rdata5','lamalfa6','audemard6','selvey6','distance6']:
            assert text.count('{'+key+'}')==1,key
        print('Overfull lines',log.count('Overfull'))
        assert not log.count('Overfull')
        assert b'Transfer to twenty further tables' in subprocess.check_output(['pdftotext','main.pdf','-'],cwd=d)
        shutil.copy(d/'main.pdf',out/'main.pdf')
        print('PASS fourteen citations. Bibliography items',text.count('\\bibitem'))
if __name__=='__main__':build(Path('results/E367'))
