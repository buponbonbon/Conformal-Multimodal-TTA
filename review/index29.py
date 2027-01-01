# RUN 538c Use explicit single-column heading before contents.
# RUN 538b Place title and guide on same single-column page.
# RUN 538 Add linked one-page guide and ten cited references, check all destinations.
import re,sys,zipfile,tempfile,subprocess,fitz,shutil
from pathlib import Path
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp)
 with zipfile.ZipFile('results/E537/source.zip') as z:z.extractall(d)
 p=d/'supplementary.tex'
 s=p.read_text()
 for f in ['appendix','prices','policies17']:
    s=s.replace(r'\input{'+f+'}',(d/(f+'.tex')).read_text())
 titles=re.findall(r'\\section\{([^}]+)\}',s)
 assert len(titles)==21
 rows=[]
 for i,t in enumerate(titles,1):
    key='guide'+str(i)
    s=s.replace(r'\section{'+t+'}',r'\section{'+t+r'}\label{'+key+'}')
    if i in (1,9,14,17):
        rows.append(r'\par\medskip\noindent\textbf{'+{1:'Data, diagnostics and reproducibility',9:'Policy comparisons and correction games',14:'Implementation, trust and policy design',17:'Repeated labels, timing and review costs'}[i]+r'}\par\smallskip')
    rows.append(r'\entry{S%d}{%s}{%s}'%(i,t,key))
 refs=[x for x in (d/'apa-refs.tex').read_text().splitlines() if re.search(r'1.5em (Argamon-Engelson|Ash|Goh|Grinsztajn|Houlsby|Kossen|Papadopoulos|Peterson|Sener|Seung),',x)]
 assert len(refs)==10
 s=s.replace(r"\begin{frontmatter}",r"\onecolumn\begin{center}\Large").replace(r"\title{",r"{").replace(r"\end{frontmatter}",r"\end{center}\bigskip")
 guide=r'''
\pdfbookmark[1]{Contents}{guide}
{\Large\bfseries Contents}\hfill{\small Page}\par\smallskip
\hrule\medskip
\newcommand{\entry}[3]{\noindent\hyperref[#3]{\makebox[3em][l]{#1}#2\dotfill\pageref*{#3}}\par}
\begingroup\hypersetup{linkcolor=black}\large
'''+ '\n'.join(rows)+r'''
\medskip\entry{}{References}{guideref}
\endgroup
\bigskip\hrule\medskip
\noindent\textbf{Review shortcuts}\par\smallskip
\noindent For a worked audit, see \hyperref[guide3]{S3}. For the baseline adaptations, see \hyperref[guide13]{S13}.
For the exhaustive checks of mandatory review costs, see \hyperref[guide21]{S21}.
\twocolumn
'''
 s=s.replace(r'\renewcommand{\thepage}{S\arabic{page}}',r'\renewcommand{\thepage}{S\arabic{page}}'+'\n'+guide)
 s=s.replace(r'\end{document}',r'''\FloatBarrier
\section*{References}\phantomsection\label{guideref}
\addcontentsline{toc}{section}{References}
\begingroup\small\raggedright\sloppy
'''+'\n'.join(refs)+'\n'+r'''\endgroup
\end{document}''')
 # Keep the source modular.
 for f in ['appendix','prices','policies17']:
    q=d/(f+'.tex')
    a=q.read_text()
    b=a
    for i,t in enumerate(titles,1):b=b.replace(r'\section{'+t+'}',r'\section{'+t+r'}\label{guide'+str(i)+'}')
    assert b in s
    s=s.replace(b,r'\input{'+f+'}')
    q.write_text(b)
 p.write_text(s)
 with zipfile.ZipFile(o/'source.zip','w',8) as z:
    for f in d.iterdir():z.write(f,f.name)
 subprocess.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode','supplementary.tex'],cwd=d,stdout=subprocess.DEVNULL,check=True)
 shutil.copy(d/'supplementary.pdf',o)
 doc=fitz.open(o/'supplementary.pdf')
 print(len(doc),[len(p.get_links()) for p in doc][:3],doc[0].get_text()[-130:])
 assert 'Overfull' not in (d/'supplementary.log').read_text()
 links=doc[0].get_links()
 assert len(links)>=25 and all(l.get('page',-1)>0 for l in links)
 for i,l in enumerate(links[:21],1):assert 'S%d.'%i in doc[l['page']].get_text()
 assert 'References' in doc[links[21]['page']].get_text()
 with zipfile.ZipFile('results/E537/Review.zip') as old,zipfile.ZipFile(o/'Review.zip','w',8) as z:
    for f in old.namelist():z.writestr(f,(o/f).read_bytes() if f in ['source.zip','supplementary.pdf'] else old.read(f))
 print('PASS 21 sections, references, 3 shortcuts and 10 sources')
