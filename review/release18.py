# RUN 464 Verify V18 releases, rebuild both layouts and replay integer results in a clean directory.
import re,zipfile,sys,subprocess,tempfile
from pathlib import Path
d=Path('results/E463')
out=Path('results/E'+sys.argv[1])
front=Path('review/paper/front.tex').read_text()
def env(name):
    return front.split('\\begin{'+name+'}')[1].split('\\end{'+name+'}')[0]
n=len(env('abstract').split())
k=len(env('keyword').split('\\sep'))
lines=['- '+x for x in Path('review/paper/highlights.txt').read_text().splitlines()]
assert n<=250 and 1<=k<=7 and 3<=len(lines)<=5 and max(map(len,lines))<=85
assert '\\author{' not in front
with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(out/'V18.zip','w',zipfile.ZIP_DEFLATED) as z:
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
    z.write('review/V18.md','README.md')
    for name in ['V17.md','safe18.py','tiny18.py','develop18.py','test18.py','roster18.txt','ab18.py','strong18.py','stats18.py','tinyplus18.py','confirm18.py','confirm18.txt','audit18.py','GATES.md','V14.md','policy15.py','zoo15.py','power16.py','transfer16.py','roster16.txt','sens16.py','cover17.py','eval17.py','check17.py','proxy17.py','ind17.py','transitions17.py','V13.md','hold14.py','replay14.py','V12.md','count13.py','exact13.py','scale13.py','compare13.py','check13.py','inv13.py','ESWA11.md','joint12.py','bench12.py','dual12.py','exact12.py','stress12.py','invert12.py','inverse.py','paired11.py','check11.py']:
        z.write('review/'+name,'internal/review/'+name)
    for pat in [*['E'+i+'/*' for i in '452 453 454 455 456 457 458 459 460 462 440 441 442 442b 443 444 445b 446 447 449'.split()],'E436/*','E437/*','E428/log.txt','E429/*','E430/*','E431b/log.txt','E432/*','E433/sources.json','E433b/sources.json','E420/*.csv','E421/log.txt','E422/*.csv','E422/log.txt','E423/*.csv','E423/log.txt','E424/sources.json','E425/*.csv','E244/fit.txt','E245/*_10.json','E382/exact.csv','E414/*.csv','E415/*.csv','E383/blind.csv','E391b/log.txt','E391b/blind.csv','E392b/bounds.csv','E411/sources.json']:
        for f in Path('results').glob(pat):z.write(f,'internal/'+str(f))
    for path in 'v8/upper.py v8/independent.py v8/nested.py v8/bounds.cpp v8/blind.py v3/data.py v10/improve9lib.py budgetlab/portfolio.py budgetlab/checkproof.py budgetlab/envelope.py budgetlab/tangent.py budgetlab/ceiling.py budgetlab/prelabel.py budgetlab/fit244.py'.split():
        z.write(path,'internal/'+path)
with tempfile.TemporaryDirectory() as folder,zipfile.ZipFile(out/'V18.zip') as z:
    assert z.testzip() is None
    z.extractall(folder)
    root=Path(folder)/'internal'
    (root/'results/Ereplay').mkdir()
    for script in ['audit18','exact13','inv13','ind17','sens16','transitions17']:
        subprocess.run([sys.executable,'review/'+script+'.py','replay'],cwd=root,check=True)
    for name,run in [('summary','447'),('stats','442b'),('transition','449')]:
        assert (root/('results/Ereplay/'+name+'.csv')).read_bytes()==(root/('results/E'+run+'/'+name+'.csv')).read_bytes()
    assert (root/'results/Ereplay/targets.csv').read_bytes()==(root/'results/E432/targets.csv').read_bytes()
print('PASS independent builds, abstract',n,'words, keywords',k,'highlights',len(lines),'max characters',max(map(len,lines)),'six embedded-font figures')

import csv
table=Path('review/paper/external14.tex').read_text().replace(chr(92)+'_', '_')
with open('results/E436/sources.csv') as f:
    rows=list(csv.DictReader(f))
    assert len(rows)==11
    for r in rows:
        assert ' & '.join([r['source'].split('/')[-1],r['first'],r['strict'],r['gain']]) in table
assert Path('review/paper/questions.tex').read_text().count('item[')==5
print('PASS 5 RQs, 11 table rows, 2 independent builds and archive checks')
