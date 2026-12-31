# RUN 472 Final section hierarchy and supplementary interpretation table.
# RUN 471 Split manuscript, supplementary figures and print audit.
from pathlib import Path
from figures19 import draw
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E463/source.zip') as z:z.extractall(d)
    draw(d)
    (d/'preview.tex').unlink()
    front=(d/'front.tex').read_text()
    pre=front[front.index('\\documentclass'):front.index('\\else')]+front[front.index('\\usepackage'):]
    (d/'front.tex').write_text(pre.replace('The guarantee assumes','A broader comparison of compatible policy paths gained 48 more decisions in 2,808 repeated cases but missed our adoption thresholds. The guarantee assumes'))
    main=(d/'main.tex').read_text()
    main=main.replace(r'\input{appendix}',r'''\section*{Supplementary material}
The accompanying supplementary PDF gives task construction, sensitivity analyses, an audit example, the reproduction map and the policy protocols (Sections S1--S9). Figures S2--S4 show price and timing sensitivity.''').replace('specified in the appendices','specified in the supplementary material')
    main=main.replace(r'\input{rules}',r'\input{rules}'+'\n'+Path('review/body19.tex').read_text())
    main=main.replace(r'\input{results18}',r'\input{results18}'+'\n'+Path('review/out19.tex').read_text())
    main=main.replace('A prospective test would','The comparison of compatible leaves allows different purchases, but the tested extension did not meet our adoption criteria. We retain B+ for the specified comparison with enhanced purchase-first. A prospective test would')
    (d/'main.tex').write_text(main)
    for p in d.glob('*.tex'):
        if p.stem=='appendix':continue
        s=p.read_text()
        for ref,n in zip(['data','tests','case','prices','extended','guard'],[1,2,3,5,7,8]):
            s=s.replace(r'\ref{app:'+ref+'}',r'Supplementary Section~S'+str(n))
        for ref,n in [('sources',1),('transferdata',2)]:
            s=s.replace(r'Table~\ref{tab:'+ref+'}',r'Supplementary Table~S'+str(n))
        p.write_text(s)
    a=(d/'appendix.tex').read_text()
    a=a[a.index(r'\section{Source'):].replace(r'Table~\ref{tab:external14}',r'The transfer table in the main article (RQ4)').replace('The archive in the introduction','The archive in the main article')
    a=a.replace('E408--409b &',r'E465--470 & Compatible leaves, repeated splits, integrity controls, arithmetic and timing.\\'+'\nE408--409b &')
    (d/'appendix.tex').write_text(a)
    sup=pre.split(r'\begin{frontmatter}')[0]+r'''
\begin{frontmatter}
\title{Supplementary material for\\Buying or verifying labels for robust AUROC comparisons under a shared budget}
\end{frontmatter}
\renewcommand{\thesection}{S\arabic{section}}
\renewcommand{\thetable}{S\arabic{table}}
\renewcommand{\thefigure}{S\arabic{figure}}
\renewcommand{\thepage}{S\arabic{page}}
\input{appendix}
\FloatBarrier
'''+Path('review/sup19.tex').read_text()+r'''
\FloatBarrier
\end{document}'''
    (d/'supplementary.tex').write_text(sup)
    with zipfile.ZipFile(o/'source.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(d.iterdir()):z.write(p,p.name)
    for name,n in [('main',6),('supplementary',4)]:
        r=subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',name+'.tex'],cwd=d,capture_output=True)
        log=(d/(name+'.log')).read_text(errors='ignore')
        problems=re.findall(r'(?m)^.*(?:Overfull|undefined|multiply defined|Missing character|^! ).*$',log)
        print(name,problems[:12])
        if r.returncode:print(log[-1200:]);raise ValueError(name)
        data=(d/(name+'.pdf')).read_bytes()
        (o/(name+'.pdf')).write_bytes(data)
        doc=fitz.open(stream=data,filetype='pdf')
        text='\n'.join(p.get_text() for p in doc)
        print(name,len(doc),len(text),re.findall(r'Figure S?\d+:',text))
        assert name!='main' or len(doc)<=25
        assert not problems and '??' not in text and len(re.findall(r'Figure S?\d+:',text))==n
    print('PASS two PDFs, main <=25 pages, 6 + 4 figures')
