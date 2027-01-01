# RUN 534c Keep the last reference on the preceding spread by tightening bibliography spacing.
# RUN 534b Group methods, specify mandatory review, compare sensitive blocks and embed fonts.
# RUN 534 Reframe five decisions and rebuild vector artwork.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E532/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    p=d/'front.tex'
    from art29 import make
    make(d)
    def edit(name,func):
        p=d/(name+'.tex')
        p.write_text(func(p.read_text()))
    abstract="""A model registry has enough money to buy some missing labels or to verify records it already holds. How many comparisons of area under the receiver operating characteristic curve (AUROC) can it defend? We distinguish the number of decisions an auditor can certify from the identity of the decisions that must survive. When reviews confirm recorded labels, our policy B+ switches from purchase to review only if the review bundle matches or exceeds every possible continuation of a purchase-first reference. Across 39 tasks with simulated prices, B+ improved 31 of 468 cases and tied the rest. When reviews can change labels, protecting specified decisions leads to a graph on records. With one changed review and one residual error, a fixed batch must contain entire connected components. Adaptive review need only complete the neighborhood of the changed record. On balanced data this can reduce the required number of reviews from all records to two. Empirical gains were more modest. On three additional sources, adaptive selection gained 37 decisions over static continuation across 408 cases and tied unrestricted selection throughout."""
    replace('front',p.read_text().splitlines()[21],abstract)
    print('words',len(abstract.split()))
    assert len(abstract.split())<200
    p=d/'main.tex'
    a=p.read_text().splitlines()
    a[2]=r"""A model registry must decide whether a new scoring rule improves discrimination enough to justify replacing the incumbent. The registry can pay to obtain missing outcomes or ask a reviewer to check existing ones. One label may affect several model comparisons. Spending the next unit on the most uncertain record can therefore leave the decision that matters unresolved."""
    a[4]=r"""The eight-row audit in Supplementary Section~S3 illustrates the difficulty. Four purchases and three checks cost 21 units. With one possible error and trustworthy review, the completed archive certifies two verdicts. No further spending can settle a third. Before the purchases, however, the best policy at the same budget guarantees zero verdicts in the worst case. The gap comes from what the auditor knows when committing funds."""
    a[412]=r"""The first decision in a label audit is what the budget must protect. If a registry needs a count, B+ can replace further purchases by a review bundle that covers every continuation of the reference under confirmation. In the 39-task comparison, this improved 31 of 468 cases. When a specific decision matters, even a tie in counts can conceal its loss."""
    a[414]=r"""For specified directions, a pair of records that can jointly reverse a verdict determines which reviews belong together. Under one changed answer and one residual error, a fixed batch must include the entire affected component. An adaptive audit can wait for the changed answer and complete its neighborhood. The resulting gap can be arbitrarily large in constructed examples. The empirical benefit depends on the data. The first fixed-margin study improved on only one of three sources, and in the follow-up the protected and unrestricted choices tied throughout.

For a completed archive, the joint bounds established 2,175 optima in 3,888 cases. The remaining 1,713 warrant intervals. For a prospective audit, matching every affordable alternative can require an unbounded budget factor. A practical next test would record actual fees and adjudicated changes, then compare time to a specified decision under a prespecified spending limit.
\section*{Funding}
This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.
\section*{Declaration of competing interest}
The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper."""
    p.write_text('\n'.join(a).replace('RQ6. How much does simultaneous protection cost?', 'RQ5. What does it cost to match every affordable policy?').replace('RQ3. Corrections and the cost of verification','RQ3. What survives a correction?').replace('RQ2. When does feedback improve acquisition?', 'RQ2. When can review replace another purchase?'))
    (d/'questions.tex').write_text(r"""We use the same test of a paired AUROC margin at two points in the audit (Figure~\ref{fig:pipeline}). Before collecting labels, the auditor must account for every answer the reference policy might receive. Once the archive is complete, the auditor can check which results were attainable and how much uncertainty remains.

\chart{.96}{pipeline}{A purchase decision and its retrospective audit. Question marks denote missing labels. The switch shown on the left is tested near the end of the budget under confirmation. If the test fails, B+ buys the next reference row and repeats. On the right, agreement of the two bounds proves optimality.}

Five questions organize the analysis.
\begin{enumerate}
\item[\textbf{RQ1}] How many comparisons can a completed archive certify at a given budget?
\item[\textbf{RQ2}] When can review replace the next purchase without losing certified decisions in aggregate?
\item[\textbf{RQ3}] If reviews can change labels, which decisions can the auditor preserve and at what cost?
\item[\textbf{RQ4}] How well do the bounds transfer to new tasks and to archives that withhold high scores?
\item[\textbf{RQ5}] What extra budget is needed to match every affordable policy on each archive?
\end{enumerate}
The distinction between counts and named decisions drives our contribution. For counts, B+ tests a proposed switch against a specified purchase policy. For named decisions, we identify the records that must be reviewed together and derive the exact price of adapting to a changed answer. We then examine how these guarantees depend on the source, the disclosure rule and the choice of comparator.
""")
    replace('external14',r'\subsection{RQ4. Does the count bound transfer to unseen tables?}',r'''\subsection{RQ4. Do the bounds transfer across tasks and disclosure rules?}
We now return to the archived comparisons of RQ1. We first vary the tasks and model families (RQ4a), then keep the tasks fixed and change which scores remain hidden (RQ4b).
\subsubsection{Transfer to unseen tables}''')
    replace('shift17',r'\subsection{RQ5. What changes when high-scoring records remain hidden?}',r'\subsubsection{Withholding high-scoring records}')
    edit('supplementary',lambda s:s.replace('the six questions','the five questions').replace('RQ4 &','RQ4a &').replace('RQ5 &','RQ4b &').replace('RQ6 &','RQ5 &'))
    edit('rules',lambda s:s.replace('Local verification architecture. The same packet is evaluated by two implementations.', 'Independent checks before storage. The browser and service evaluate the same packet using different calculations.'))
    for name in ['front','supplementary']:
        edit(name,lambda s:s.replace('OpenAI Codex assisted with the drawing code.', 'Drawing code assisted by OpenAI Codex.'))
    (d/'drawings.py').write_text(Path('review/art29.py').read_text()+"\nif __name__=='__main__':\n from pathlib import Path\n make(Path('.'))\n")
    replace('front','Adaptive review need only complete the neighborhood of the changed record. On balanced data this can reduce the required number of reviews from all records to two.', 'An adaptive policy reviews the required records and any remaining neighbors of a changed record. In a balanced construction with one mandatory record, this reduces the worst-case cost from all records to two at equal prices.')
    replace('main',r'\section{Problem formulation}',r"""For a Boolean test of whether a direction survives, a minimal set of label flips that changes the answer is a sensitive block in decision tree terminology (Buhrman \& de Wolf, 2002). When every single flip is harmless, each reversing pair is such a block. The audit imposes a further restriction. One change occurs inside the review batch and the other outside, so only pairs crossing the batch boundary matter. This restriction explains the role of connected components below.

\section{Problem formulation}""")
    replace('apa-refs','1.5em Chlamtáč',r"""1.5em Buhrman, H., \& de Wolf, R. (2002). Complexity measures and decision tree complexity: A survey. \emph{Theoretical Computer Science}, \emph{288}, 21--43. \url{https://doi.org/10.1016/S0304-3975(01)00144-X}\par\smallskip
\par\noindent\hangindent=1.5em Chlamtáč""")
    a,b=(d/'main.tex').read_text().split(r'\section{Proposed method}')
    b,c=b.split(r'\section{Experimental setup}')
    lower=lambda s:s.replace(r'\subsection{',r'\subsubsection{')
    b=lower(b)
    for file in ['guard18','shared','rules']:edit(file,lower)
    for marker,label in [(r'\subsubsection{Exact evaluation','Choosing between purchase and review'),(r'\input{shared}','Allocating a shared budget across comparisons'),(r'\subsubsection{The cost of matching','Choosing a comparator and verifying the audit'),(r'\subsubsection{When repeat','Responding to corrections'),(r'\subsubsection{Which records','Protecting specified decisions')]:
        assert b.count(marker)==1
        b=b.replace(marker,'\\subsection{'+label+'}\n'+marker)
    (d/'main.tex').write_text(a+r'\section{Proposed method}'+b+r'\section{Experimental setup}'+c)
    edit('apa-refs',lambda s:s.replace(r'\par\smallskip',r'\par\vspace{1pt}'))
    print('final words',len((d/'front.tex').read_text().split('begin{abstract}')[1].split(r'\end{abstract}')[0].split()))
    with zipfile.ZipFile(o/'source.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(d.iterdir()):z.write(p,p.name)
    for name,n in [('main',6),('supplementary',5)]:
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
    print('PASS two PDFs, main <=25 pages, 6 + 5 figures')
