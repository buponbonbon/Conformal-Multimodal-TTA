# RUN 419 Verify ESWA files and independent LaTeX rebuild, separate author template and internal material.
import re,zipfile,sys,subprocess,tempfile
from pathlib import Path
d=Path('results/E418')
out=Path('results/E'+sys.argv[1])
front=Path('review/paper/front.tex').read_text()
def env(name):
    return front.split('\\begin{'+name+'}')[1].split('\\end{'+name+'}')[0]
n=len(env('abstract').split())
k=len(env('keyword').split('\\sep'))
lines=['- '+x for x in Path('review/paper/highlights.txt').read_text().splitlines()]
assert n<=250 and 1<=k<=7 and 3<=len(lines)<=5 and max(map(len,lines))<=85
assert '\\author{' not in front
with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(out/'V11.zip','w',zipfile.ZIP_DEFLATED) as z:
    with zipfile.ZipFile(d/'source.zip') as source: source.extractall(folder)
    for mode in ['main','preview']:
        subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',mode+'.tex'],cwd=folder,check=True,stdout=subprocess.DEVNULL)
        def text(f):return subprocess.check_output(['pdftotext',str(f),'-'])
        assert text(Path(folder)/(mode+'.pdf'))==text(d/(mode+'.pdf'))
    assert text(d/'preview.pdf').count(b'OpenAI Codex')==7
    z.write(d/'preview.pdf','anonymous/preview.pdf')
    z.write(d/'source.zip','anonymous/source.zip')
    z.writestr('anonymous/highlights.txt','\n'.join(lines)+'\n')
    for i,name in zip(['1','2','3','4','5','C.1'],['pipeline','system','outcomes','sources','forest','graphical-abstract']):
        f=Path(folder)/(name+'.pdf')
        fonts=subprocess.check_output(['pdffonts',str(f)],text=True).splitlines()[2:]
        assert fonts and all(row.split()[-5]=='yes' for row in fonts)
        z.write(f,'anonymous/Figure_'+i+'.pdf')
    z.write('review/title-page.tex','author-only/title-page.tex')
    z.write('review/ESWA11.md','README.md')
    for name in ['V11.md','inverse.py','paired11.py','check11.py']:
        z.write('review/'+name,'internal/review/'+name)
    for pat in ['E414/*.csv','E415/*.csv','E383/blind.csv','E391b/blind.csv','E392b/bounds.csv','E411/sources.json']:
        for f in Path('results').glob(pat):z.write(f,'internal/'+str(f))
with zipfile.ZipFile(out/'V11.zip') as z:assert z.testzip() is None
print('PASS independent builds, abstract',n,'words, keywords',k,'highlights',len(lines),'max characters',max(map(len,lines)),'six embedded-font figures')
