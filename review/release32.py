# RUN 590 Rebuild anonymous manuscripts from distributed sources and verify release inventory.
from pathlib import Path
import sys,tempfile,zipfile,subprocess as sp,shutil,re,fitz
o=Path('results/E'+sys.argv[1])
b=Path('results/E589b')
title='Bounding the Cost of Model Audits: Certified AUROC Comparisons under a Shared Label Budget'
for p in ['title32.tex','cover32.txt']:assert title in Path('review',p).read_text()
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
    assert s.count('hangindent=1.5em')==(56 if n=='main' else 24)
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
 ev.write_bytes(zipfile.ZipFile('results/E552/Review.zip').read('evidence.zip'))
 with zipfile.ZipFile(ev,'a',8) as z:
    z.write('review/replay32.txt','v32/README.txt')
    for script in 'hyper free field verify cal hold ui'.split():
        f='review/'+script+'32.py';z.write(f,'v32/'+f)
    for f in ['review/decision32.html','results/E568/external.csv','results/E549/time.csv','results/E549d/time.csv','results/E549d/final.csv']:
        z.write(f,'v32/'+f)
    for f in ['review/free32.py','review/rescue32.py','review/search32.py','results/E588/rescue.csv','results/E564/paired.csv']:
        z.write(f,'v30/'+f)
 zipfile.ZipFile(ev).extractall(d/'extract')
 for folder,script,tag,name in [('v30','rescue','588','rescue'),('v32','field','568','external'),('v32','free',None,None),('v32','hyper',None,None),('v32','verify',None,None),('v32','hold',None,None),('v32','cal',None,None)]:
    root=d/'extract'/folder;trial=root/'results/Etrial';trial.mkdir(exist_ok=True)
    ans=sp.check_output([sys.executable,'review/'+script+'32.py','trial'],cwd=root,text=True)
    if tag:assert (trial/(name+'.csv')).read_bytes()==(root/('results/E'+tag)/(name+'.csv')).read_bytes()
    print('replay',script,ans.strip().splitlines()[-1])
 shutil.copy('review/decision32.html',o)
 assert len(order)==12
 with zipfile.ZipFile(o/'Review.zip','w',8) as z:
    for name in ['main.pdf','supplementary.pdf','source.zip']:z.write(b/name,name)
    z.write(d/'highlights.txt','highlights.txt')
    z.write(ev,'evidence.zip')
    for k,name in order:z.write(d/(k+'.pdf'),'figures/'+name+'.pdf')
 with zipfile.ZipFile(o/'Authors.zip','w',8) as z:
    for name in ['title32.tex','cover32.txt','checklist32.md']:z.write('review/'+name,name)
 for name in ['Review.zip','Authors.zip']:assert zipfile.ZipFile(o/name).testzip() is None
print('PASS clean rebuild identical text, 56 + 24 references, 12 figures, separate review and author packages')
