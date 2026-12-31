# RUN 502 V23 six questions, two policy theorems, threat model and audit controls.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E493/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    replace('main','S1--S13','S1--S15')
    replace('questions','five research questions','six research questions')
    replace('questions',r'\end{enumerate}',r'''\item[\textbf{RQ6}] What budget lets one policy match every feasible competitor on each possible archive, and how much can one missed certification save?
\end{enumerate}''')
    replace('main',r'\input{rules}',Path('review/theory23.tex').read_text()+'\n'+r'\input{rules}')
    replace('main',r'\input{shift17}',r'''\input{shift17}
\subsection{RQ6. How much does simultaneous protection cost?}
On the first 48 small panels, 475 of 768 cases had zero attainable count for every archive. Among the remaining 293, exact adaptive coverage cost more than the competitor budget in 129 cases. In a second batch the corresponding count was 125 of 314. Allowing a shortfall of one reduced the number requiring extra funds to four in each batch (Table~\ref{tab:cover}). For a target of one, that allowance removes the requirement entirely. An auditor should first decide whether missing any such decision is acceptable.

\tabstart{tab:cover}{Simultaneous protection across 768 budget cases per batch. Excess counts cases requiring more than the competitor budget. Saving counts cases where adaptive coverage costs less than static coverage at zero tolerance.}
\begin{tabular}{@{}lrrrrr@{}}\toprule
Batch & Fixed excess & Adaptive excess & Adaptive excess ($t=1$) & Saving & Largest adaptive excess\\\midrule
First & 160 & 129 & 4 & 93 & 6\\
Second & 177 & 125 & 4 & 118 & 7\\\bottomrule
\end{tabular}\tabend

Across both batches, the adaptive cost was strictly below the fixed cost in 211 cases. The local browser shows both prices separately from the worst-case count. Supplementary Sections~S14 and S15 describe independent checks and trust boundaries.''')
    replace('main','Our local tool computes','We assume trustworthy scores, declared prices and error caps. The local service checks submitted calculations and stored history under a trusted host and an external checkpoint. Compromise of the host or credentials is outside this model. Our local tool computes')
    replace('main','A prospective test would','Matching every affordable competitor is a different commitment. Even one comparison can require an unbounded budget factor, so practitioners should specify the reference or the permitted shortfall before selecting a policy. A prospective test would')
    replace('supplementary',r'\end{document}',Path('review/extra23.tex').read_text()+r'\end{document}')
    old=(d/'front.tex').read_text().split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0]
    replace('front',old,'\n'+Path('review/abstract23.txt').read_text())
    prefix=r'\par\noindent\hangindent=1.5em '
    for key,ref in [('DeLong',r'Cicalese, F., \& Laber, E. S. (2011). On the competitive ratio of evaluating priced functions. \emph{Journal of the ACM, 58}(3), 1--40. \url{https://doi.org/10.1145/1970392.1970393}'),('Mann, H.',r'Liu, A. H.-H., \& Mande, N. S. (2026). Instance complexity of Boolean functions. \emph{Discrete Mathematics \& Theoretical Computer Science, 28}(2). \url{https://doi.org/10.46298/dmtcs.15917}')]:
        replace('apa-refs',prefix+key,prefix+ref+r'\par\smallskip'+'\n'+prefix+key)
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
