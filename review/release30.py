# RUN 547 Rebuild anonymous manuscripts from distributed sources and verify release inventory.
from pathlib import Path
import sys,tempfile,zipfile,subprocess as sp,shutil,re,fitz
o=Path('results/E'+sys.argv[1])
b=Path('results/E545b')
title='Bounding the Cost of Model Audits: Certified AUROC Comparisons under a Shared Label Budget'
for p in ['title30.tex','cover30.txt']:assert title in Path('review',p).read_text()
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 zipfile.ZipFile(b/'source.zip').extractall(d)
 order=[]
 assert title in (d/'front.tex').read_text() and title in (d/'supplementary.tex').read_text()
 for n in ['main','supplementary']:
    s=re.sub(r'\\input\{([^}]+)\}',lambda m:(d/(m[1]+'.tex')).read_text(),(d/(n+'.tex')).read_text())
    figs=re.findall(r'\\chart\{[^}]*\}\{([^}]+)\}',s)
    for i,k in enumerate(figs,1):
        assert 'ref{fig:'+k+'}' in s,k
        order.append((k,'Figure_'+('S' if n!='main' else '')+str(i)))
    for k in re.findall(r'\\(?:label|tabstart)\{(tab:[^}]+)\}',s):assert 'ref{'+k+'}' in s,k
    assert s.count('hangindent=1.5em')==(46 if n=='main' else 19)
    sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=d,capture_output=True,check=True)
    pdf=n+'.pdf'
    def txt(p):return sp.check_output(['pdftotext','-layout',str(p),'-'])
    assert txt(d/pdf)==txt(b/pdf)
    doc=fitz.open(d/pdf)
    assert not doc.metadata['author']
    print('matched',n,len(doc))
    shutil.copy(b/pdf,o)
 print(order)
 assert len(order)==12
 with zipfile.ZipFile(o/'Review.zip','w',8) as z:
    for name in ['main.pdf','supplementary.pdf','source.zip']:z.write(b/name,name)
    z.write(d/'highlights.txt','highlights.txt')
    z.write('results/E546/evidence.zip','evidence.zip')
    for k,name in order:z.write(d/(k+'.pdf'),'figures/'+name+'.pdf')
 with zipfile.ZipFile(o/'Authors.zip','w',8) as z:
    for name in ['title30.tex','cover30.txt','checklist30.md']:z.write('review/'+name,name)
 for name in ['Review.zip','Authors.zip']:assert zipfile.ZipFile(o/name).testzip() is None
print('PASS clean rebuild identical text, 46 + 19 references, 12 figures, separate review and author packages')
