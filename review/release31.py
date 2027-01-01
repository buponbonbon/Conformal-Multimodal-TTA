# RUN 552 Rebuild anonymous manuscripts from distributed sources and verify release inventory.
from pathlib import Path
import sys,tempfile,zipfile,subprocess as sp,shutil,re,fitz
o=Path('results/E'+sys.argv[1])
b=Path('results/E551b')
title='Bounding the Cost of Model Audits: Certified AUROC Comparisons under a Shared Label Budget'
for p in ['title31.tex','cover31.txt']:assert title in Path('review',p).read_text()
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 zipfile.ZipFile(b/'source.zip').extractall(d)
 order=[]
 title=title.replace('Audits: Certified',r'Audits:\\Certified')
 assert title in (d/'front.tex').read_text() and title in (d/'supplementary.tex').read_text()
 for n in ['main','supplementary']:
    s=re.sub(r'\\input\{([^}]+)\}',lambda m:(d/(m[1]+'.tex')).read_text(),(d/(n+'.tex')).read_text())
    figs=re.findall(r'\\chart\{[^}]*\}\{([^}]+)\}',s)
    for i,k in enumerate(figs,1):
        assert 'ref{fig:'+k+'}' in s,k
        order.append((k,'Figure_'+('S' if n!='main' else '')+str(i)))
    for k in re.findall(r'\\(?:label|tabstart)\{(tab:[^}]+)\}',s):assert 'ref{'+k+'}' in s,k
    assert s.count('hangindent=1.5em')==(52 if n=='main' else 21)
    sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=d,capture_output=True,check=True)
    pdf=n+'.pdf'
    def txt(p):return sp.check_output(['pdftotext','-layout',str(p),'-'])
    assert txt(d/pdf)==txt(b/pdf)
    doc=fitz.open(d/pdf)
    assert not doc.metadata['author']
    print('matched',n,len(doc))
    shutil.copy(b/pdf,o)
 print(order)
 assert set(re.findall(r'arxiv.org/abs/([\d.]+)',(d/'apa-refs.tex').read_text()))=={'2611.26770','2609.18622','2611.01712','2612.28508'}
 for k,name in order:
    doc=fitz.open(d/(k+'.pdf'));page=doc[0]
    assert not [w for w in page.get_text('words',clip=fitz.INFINITE_RECT()) if w[0]<-1 or w[1]<-1 or w[2]>page.rect.width+1 or w[3]>page.rect.height+1]
    assert all(x.split()[-5]=='yes' for x in sp.check_output(['pdffonts',d/(k+'.pdf')],text=True).splitlines()[2:])
 ev=d/'evidence.zip'
 shutil.copy('results/E546/evidence.zip',ev)
 with zipfile.ZipFile(ev,'a',8) as z:
    z.write('review/replay31.txt','v31/README.txt')
    for p in ['review/time31.py','review/queue31.py','review/check31.py','results/E549/time.csv','results/E549d/time.csv','results/E549d/final.csv']:
        z.write(p,'v31/'+p)
 zipfile.ZipFile(ev).extractall(d/'extract')
 root=d/'extract/v31';trial=root/'results/Etrial';trial.mkdir()
 for script,tag in [('time','549'),('queue','549d'),('check',None)]:
    ans=sp.check_output([sys.executable,'review/'+script+'31.py','trial'],cwd=root,text=True)
    if tag:
        for f in (root/('results/E'+tag)).glob('*.csv'):assert f.read_bytes()==(trial/f.name).read_bytes()
    else:assert 'PASS 468 blocks' in ans
    print('replay',script,'matched')
 assert len(order)==12
 with zipfile.ZipFile(o/'Review.zip','w',8) as z:
    for name in ['main.pdf','supplementary.pdf','source.zip']:z.write(b/name,name)
    z.write(d/'highlights.txt','highlights.txt')
    z.write(ev,'evidence.zip')
    for k,name in order:z.write(d/(k+'.pdf'),'figures/'+name+'.pdf')
 with zipfile.ZipFile(o/'Authors.zip','w',8) as z:
    for name in ['title31.tex','cover31.txt','checklist31.md']:z.write('review/'+name,name)
 for name in ['Review.zip','Authors.zip']:assert zipfile.ZipFile(o/name).testzip() is None
print('PASS clean rebuild identical text, 52 + 21 references, 12 figures, separate review and author packages')
