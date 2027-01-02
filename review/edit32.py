# RUN 589b Integrate occurrence audit and qualify terminal uncertainty.
# RUN 589 Build main and supplementary documents with the complexity boundary and timing controls.
from pathlib import Path
import zipfile,sys,tempfile,subprocess as sp,re,fitz,shutil
o=Path('results/E'+sys.argv[1])
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
zipfile.ZipFile('results/E551b/source.zip').extractall(d)
def read(n):return (d/(n+'.tex')).read_text()
def write(n,s):(d/(n+'.tex')).write_text(s)
def note(k):return Path('review/'+k+'32.tex').read_text()
a=r"""An audit team can buy missing labels or verify existing ones. Can waiting for a reply make a model comparison defensible when no fixed batch can? We study paired differences in area under the receiver operating characteristic curve (AUROC) under a shared budget. For specified decisions and one possible error outside the batch, we characterize exactly when adaptive review succeeds and give a polynomial algorithm for the cheapest fixed batch or a proof of infeasibility. With two outside errors, both cost problems become NP-hard even for balanced classes and strict rankings. In a retrospective analysis of 3,060 blocks from 18 sources, 34 admitted only adaptive review and 2,032 admitted neither strategy. We replayed human responses with two possible changes inside the batch and one error outside. On twelve-row blocks, adaptive review reduced requested response time by 60.3\% for lexical decisions and 50.8\% for brightness judgments. On the same images, changing block size from twelve to sixty-four removed a 62.9\% saving. The results show how to screen an archive before committing a team to sequential review."""
print('words',len(a.split()));assert len(a.split())<200
write('front',re.sub(r'(?<=\\begin{abstract}\n).*?(?=\n\\end{abstract})',lambda m:a,read('front'),flags=re.S))
s=read('main')
s=s[:s.index('An audit team')]+r"""An audit team must check two records. Reviewing a third could resolve a dispute, yet adding it to the original batch could make a different decision impossible to defend. The distinction is when the third check is requested. If the first two answers have already exhausted the allowance for corrections, a third reviewed record must confirm under the model. We show that this timing difference can determine whether any valid plan exists.

"""+s[s.index('A model registry'):]
start=s.index(r'\subsubsection{Sequential corrections');end=s.index(r'\paragraph{Named batches.')
extra=s[start:end].replace(r'\subsubsection',r'\subsection')
s=s[:start]+r"""\paragraph{Time and stopping controls.}
In 222 of 240 small scheduling cases, changing which row to review next improved the expected count over optimizing when to stop along a fixed order. Transfer to additional sources was mixed. Section~S27 reports the deadline, scaling and flagged-record studies, including failed transfer criteria.

"""+s[end:]
s=s.replace(r'\section{Experimental setup}',note('boundary')+'\n'+r'\section{Experimental setup}')
s=s.replace(r'\FloatBarrier\input{external14}',note('field')+'\n'+r'\FloatBarrier\input{external14}')
s=s.replace('The response-time study found savings in only two to three blocks per 106.',r'With multiple changes, adaptation can restore feasibility. The distinction between one and two residual errors determines whether fixed review admits a polynomial solution unless P equals NP. Observed effort varied sharply with block size.')
s=s.replace('Sections S1--S23','Sections S1--S27').replace('The flagged-record study uses','The external response studies use public R package datasets described in Section S26. The flagged-record study uses')
s=s.replace(r'\paragraph{Limits of the new analyses.}',r'\paragraph{Limits of the new analyses.} The response tasks use proxy scores and repeated judgments. The error caps are assumptions. The recorded time reductions do not establish monetary savings or the reliability of a reviewer.')
s=s.replace('OpenAI Codex assisted','OpenAI Codex assisted')
s=s.replace(r'\paragraph{When jointly pricing risk matters.}',r'''\paragraph{How often does adaptation restore feasibility?}
In a secondary analysis of 3,060 blocks from 18 sources, 716 had no eligible direction and 2,032 admitted no valid policy. Of the 312 remaining blocks, 34 across 14 sources admitted only adaptive review. In nine others, both policies were feasible and adaptation strictly reduced the worst cost. Here we protected directions stable to one flip while allowing two changes inside and one outside (Section~S25). Requiring stability to two flips instead rules out infeasibility because the full batch is then safe.

\paragraph{When jointly pricing risk matters.}''')
s=s.replace('The response tasks use','The response tasks use')
write('main',s)
s=read('questions').replace('If a label changes, how should the auditor balance review fees against losses on specific decisions?', 'When can adaptive review protect named decisions that no fixed batch can preserve, and at what cost?')
s=s[:s.index('Our contributions')]+r"""We derive two-sided bounds on the cost of reaching a count, a rule for switching from acquisition to review, and feasibility and cost criteria for named decisions. For the last problem, allowing one more residual error changes the computational complexity.
"""
write('questions',s)
s=read('position').replace('Four recent preprints',r"""The propagation step in our fixed audit uses classical Horn implications (Dowling \& Gallier, 1984). The hardness argument uses vertex cover (Karp, 1972). What requires proof here is the realization of the necessary reversal families by paired AUROC rankings on one balanced archive, and the distinction between fixed and response-dependent feasibility.

Four recent preprints""")
write('position',s)
s=read('supplementary').replace(r'\medskip\entry{}{References}',r"""\entry{S25}{Multiple changes and the complexity boundary}{guide25}
\entry{S26}{External response times and transfer}{guide26}
\entry{S27}{Additional sequential and transfer controls}{guide27}
\medskip\entry{}{References}""")
s=s.replace(r'\FloatBarrier\section*{References}',note('proof')+'\n'+note('extra')+'\n'+extra+r'\FloatBarrier\section*{References}')
write('supplementary',s)
for n in ['apa-refs','supplementary']:
 s=read(n)
 for before,line in [('DUMMY' if n=='supplementary' else 'Efron,',r'Dowling, W. F., \& Gallier, J. H. (1984). Linear-time algorithms for testing the satisfiability of propositional Horn formulae. \emph{Journal of Logic Programming, 1}(3), 267--284. \url{https://doi.org/10.1016/0743-1066(84)90014-1}'),
 ('Gal,',r'Freeman, E., Heathcote, A., Chalmers, K., \& Hockley, W. (2010). Item effects in recognition memory for words. \emph{Journal of Memory and Language, 62}(1), 1--18. \url{https://doi.org/10.1016/j.jml.2009.09.004}'),
 ('Kossen,',r'Karp, R. M. (1972). Reducibility among combinatorial problems. In R. E. Miller \& J. W. Thatcher (Eds.), \emph{Complexity of computer computations} (pp. 85--103). Plenum Press. \url{https://doi.org/10.1007/978-1-4684-2001-2_9}'),
 ('Satoh,' if n=='apa-refs' else 'Sener,',r'Ratcliff, R., \& Rouder, J. N. (1998). Modeling response times for two-choice decisions. \emph{Psychological Science, 9}(5), 347--356. \url{https://doi.org/10.1111/1467-9280.00067}')]:
    if before=='DUMMY':continue
    tag=r'\par\noindent\hangindent=1.5em '
    assert tag+before in s
    s=s.replace(tag+before,tag+line+r'\par\vspace{1pt}'+'\n'+tag+before)
 write(n,s)
(d/'highlights.txt').write_text("""An adaptive audit can protect decisions that no fixed batch can preserve.
With one outside error, a closure rule finds the cheapest valid fixed batch.
Two outside errors make both cost problems NP-hard on balanced rankings.
Only adaptive review was feasible in 34 blocks across 14 sources.
Time savings on the same images disappear when the audit block size changes.
""")
assert max(map(len,(d/'highlights.txt').read_text().splitlines()))<=85
with zipfile.ZipFile(o/'source.zip','w',8) as z:
 for p in d.iterdir():z.write(p,p.name)
errors=[]
for n in ['main','supplementary']:
 r=sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=d,capture_output=True)
 log=(d/(n+'.log')).read_text()
 if r.returncode:raise ValueError(log[-1100:])
 errors+=re.findall('.*(?:Overfull|undefined references|multiply defined|Missing character).*',log)
 doc=fitz.open(d/(n+'.pdf'));print(n,len(doc),errors)
 shutil.copy(d/(n+'.pdf'),o)
 assert not doc.metadata['author'] and '??' not in ' '.join(p.get_text() for p in doc)
 if n=='main':assert len(doc)<=25
 else:
    links=doc[0].get_links()
    print('links',len(links))
    assert len(links)==31 and all('S%d.'%i in doc[l['page']].get_text() for i,l in enumerate(links[:27],1))
    assert 'References' in doc[links[27]['page']].get_text()
assert not errors
print('PASS main and supplement, linked S27 and 4 directly competing preprints')
