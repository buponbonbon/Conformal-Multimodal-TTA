# RUN 488 Final manuscript, same five research questions with complementary controls.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E477/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    replace('main','S1--S10','S1--S12')
    replace('main',r'\input{position}',r'''\input{position}
ReHedge studies prediction on drifting streams under an annotation budget (Duan et al., 2026). DriftGuard studies coverage under distribution shift (Moussa, 2026). Our endpoint is the number of fixed ranking comparisons that survive every permitted completion. The additional experiments below distinguish this endpoint from the cost of attaining a target.''')
    replace('main',r'\subsection{RQ3.',r'''\paragraph{Which decisions must survive?}
For auditors who require the same comparisons, we tested a stricter version of B+. Write $D_\ell$ for the comparisons certified at reference leaf $\ell$ and $D_R$ for those certified by a proposed review bundle. The switch preserves every reference comparison on every reply path exactly when
\[
\bigcup_{\ell}D_\ell\subseteq D_R.
\]
Necessity follows by taking the path to any leaf containing a missing comparison. Sufficiency follows by inclusion on the realized path. With confirmation only, both plans admit the same fully recorded archive on that path, so their certified verdicts cannot disagree on a shared pair.

On 37 additional binary tasks constructed from PMLB (Olson et al., 2017), B+ improved 25 of 444 cases, tied 419 and gained 26 decisions over enhanced purchase-first. The median paired time ratio was 1.41. One reference pair was lost. The inclusion rule retained all reference pairs, improved 24 cases and tied 420. Use this stricter test when the identity of a comparison matters. The median reduction in the first tested budget attaining a common target was zero. A single nested purchase-first sequence also yielded fewer decisions in aggregate than restarting B+ at each budget (Supplementary Section~S11).

\subsection{RQ3.''')
    replace('main',r'\input{external14}',r'''\paragraph{When a review can correct the record.}
We also tested a separate small game allowing one review correction. Applying a confirmation-only test would have accepted 31 unsafe bundles. A switch conditioned on all allowed correction scenarios avoided those losses. Of 120 budget cases, only ten admitted a positive worst-case count. The guarded policy reached the exact maximum in eight of those ten and all 110 zero cases. Two positive cases remained suboptimal. These results concern a separate rule with a simple fixed-order comparator. They do not extend the guarantee of B+ to label changes (Supplementary Section~S12).
\input{external14}''')
    replace('supplementary',r'\end{document}',Path('review/extra21.tex').read_text()+r'\end{document}')
    for key,ref in [('Fajri',r'Duan, H., Zhang, H., Wu, J., Wang, M., Li, Y., Liu, L., \& Huang, H. (2026). \emph{ReHedge: Replay-enhanced Hedge for active learning under audited annotation budgets on imbalanced drifting streams}. arXiv. \url{https://doi.org/10.48550/arXiv.2612.13138}'),('Papadopoulos',r'Moussa, M. (2026). Auditing conformal prediction under distribution shift: A detectability boundary, exact label-budget design, and repair. \emph{International Journal of Data Science and Analytics, 23}, Article 8. \url{https://doi.org/10.1007/s41060-026-01363-8}'),('Papadopoulos',r'Olson, R. S., La Cava, W., Orzechowski, P., Urbanowicz, R. J., \& Moore, J. H. (2017). PMLB: A large benchmark suite for machine learning evaluation and comparison. \emph{BioData Mining, 10}, Article 36. \url{https://doi.org/10.1186/s13040-017-0154-4}')]:
        prefix=r'\par\noindent\hangindent=1.5em '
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
