# RUN 510b Clarify stage denominators, emphasize disagreements and fix supplementary hierarchy.
# RUN 510 Rebuild audit manuscript with repeat labels and comparative figures.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E507/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    import plots25
    plots25.make(d)
    for name in ['front','supplementary']:
        replace(name,r'\begin{document}',r'''\makeatletter
\def\els@aparagraph[#1]#2{\elsparagraph[#1]{#2}}
\def\els@bparagraph#1{\elsparagraph*{#1}}
\makeatother
\begin{document}''')
    replace('position','Two close comparisons help locate the contribution. ','')
    replace('position','derive optimistic and pessimistic metric values in the presence of missing outcomes, including ROC-AUC.', 'use multiple imputation to estimate metrics including ROC-AUC with missing labels.')
    replace('position','Li (2026) bounds',r'''Fernández-Barrios et al. (2026) ask whether labeling disagreements identifies an F1 ranking. Across 3,200 model pairs they study the ambiguity left by shared unobserved outcomes. The common completion is also essential here. The algebra differs. For paired AUROC the class-count denominator is common to both scores, so at fixed prevalence an exchange of labels acts linearly on a rank contrast. The further decision is whether a paid review can replace an entire continuation under nested error limits. We claim neither the shared-completion principle nor the observation that disagreement sampling can leave rankings unresolved.

Li (2026) bounds''')
    replace('position','Goyal (2026) &',r'''Fernández-Barrios et al. (2026) & F1 ordering after labeling disagreements & We price two actions and compare policies on every reply path for fixed AUROC rankings.\\
Goyal (2026) &''')
    replace('position','The repository description overlaps directly. Equivalence of the underlying algorithms remains unresolved.', 'The metadata describe zero-margin reversals on synthetic data. Algorithmic equivalence remains open.')
    replace('apa-refs',r'\emph{Model evaluation in the dark: Robust classifier metrics with missing labels}. \url{https://doi.org/10.48550/arXiv.2504.18385}',r'Model evaluation in the dark: Robust classifier metrics with missing labels. \emph{Proceedings of Machine Learning Research}, 258, 1909--1917. \url{https://proceedings.mlr.press/v258/dervovic25a.html}')
    for key,ref in [('Fisher,',r'Fernández-Barrios, R., Pastor-López, I., González-Santocildes, A., \& García Bringas, P. (2026). \emph{When disagreement labels do not identify F1 rankings}. arXiv. \url{https://arxiv.org/abs/2611.01712}'),('Poss,',r'Peterson, J. C., Battleday, R. M., Griffiths, T. L., \& Russakovsky, O. (2019). Human uncertainty makes classification more robust. \emph{Proceedings of the IEEE/CVF International Conference on Computer Vision}. \url{https://arxiv.org/abs/1908.07086}')]:
        t=r'\par\noindent\hangindent=1.5em '
        replace('apa-refs',t+key,t+ref+r'\par\smallskip'+'\n'+t+key)
    replace('evidence','Counts before the joint test. A positive-budget optimum can be zero. Each column totals 648. Small segments are included even when their labels would overlap.', 'Final status after joint testing. Each row partitions 648 cases into proven zero, proven positive and unresolved optima.')
    replace('evidence',r'Figure~\ref{fig:outcomes} shows why this distinction matters.',r'Figure~\ref{fig:outcomes} shows the final counts after joint testing. The following diagnostics use the earlier individual bound.')
    replace('evidence','Individual-bound coverage out of 216 positive-budget cases per source. The difference combines the reserve and offline search.', 'Cumulative matches out of 216 cases per source. The order attributes interactions to the later step. Reserve precedes offline search here.')
    replace('evidence','individual reserve baseline used in Figures','individual reserve baseline before the last step in Figures')
    replace('supplementary','the five questions','the six questions')
    replace('supplementary',r'missingness mechanism.\\\bottomrule',r'''missingness mechanism.\\
RQ6 & Two batches of 768 budget cases each compare the cost of covering all affordable competitors. & Small exact games quantify the price on those instances. The worst-case construction gives no population frequency.\\\bottomrule''')
    p=d/'main.tex'
    a=p.read_text().splitlines(True)
    assert a[184].startswith(r'\subsection{RQ2')
    extra=''.join(a[185:251]+a[252:266]).replace('Both trees, including terminal costs, are available in the supplementary tree file.','').replace('summarize the main comparison','summarize the adaptive comparison')
    replace('supplementary',r'\end{document}',r'''\FloatBarrier
\section{Policy development and alternative purchase choices}
These experiments motivated the fixed-budget comparison. The cumulative scores below count a comparison again at each budget. They should not be read as terminal counts for B+.
'''+extra+r'''
\FloatBarrier
\section{Repeat annotation protocol}
We used the raw archive at \url{https://github.com/jcpeterson/cifar-10h} (Peterson et al., 2019). After removing attention trials and nonpositive times we kept the earliest trial per worker and image. All 10,000 images had at least 22 distinct workers. With NumPy generator seed 509 we permuted images in index order and formed 39 disjoint panels of 256, discarding the last 16. The same generator selected 179 visible rows per panel.

In increasing worker ID order, code classes 2 through 7 as animal and the remainder as vehicle. For offsets 0 through 9 compare the mean of the next five votes against the mean of the following three. These overlapping vote scores deliberately induce ties. They are fixed human scores, not trained classifiers. Price each action at the median time of the first twenty votes divided by 250 ms and rounded up. Thus price varies by image but ignores any systematic difference between buying and reviewing. Neither score nor price uses votes 21 and 22. Treat vote 21 as the archive and reserve vote 22 for checking planned reviews. Different workers may recur across images.

\begin{center}\small
\begin{tabular}{rrrrr}\toprule
Scale & Review & Halt & Compatible$^*$ & Total\\\midrule
16 & 64 & 4 & 97 & 117\\
32 & 70 & 4 & 96 & 117\\
48 & 76 & 8 & 93 & 117\\
64 & 80 & 9 & 91 & 117\\\bottomrule
\end{tabular}
\end{center}
Multiply scale by the rounded-up median panel price. Each scale crosses 39 panels with $(e,r)$ in $\{(1,0),(3,1),(5,0)\}$. Review counts B+ plans containing reviews. Halt counts plans with any binary disagreement on these rows. $^*$Compatible counts all plans without such a disagreement whose disclosed and reviewed labels differ from the dataset classes within both respective caps. This includes plans without reviews. The columns overlap.

An independent shift calculation reproduced both terminal counts throughout. Both rules met budget. On the 377 cases passing both checks for both rules B+ improved 153 and tied 224, gaining 267 decisions. Selection depends on the actions and outcomes, so this conditional comparison cannot estimate a deployment effect. The full grid includes counterfactual plans that would have stopped. No answer from a stopped plan is treated as a successful correction.
\end{document}''')
    a[185:251]=[r'''The fixed-budget comparison is the primary policy test. On the earlier cumulative endpoint the adaptive rule cleared only 35 of 42 adjusted lower bounds. A later alternative that changed the purchase gained 48 decisions across 2,808 cases but required a median time ratio of 2.31. Supplementary Section~S16 gives both analyses, including failed comparisons.
''']+['']*65
    a[252:266]=[r'''\chart{.94}{switch}{B+ against enhanced purchase-first at fixed budgets. Parentheses count tasks. Net gain sums additional verdicts. Time is the median paired ratio, including redundant reference calculations in the confirmation run. The new split reuses development tasks.}
Figure~\ref{fig:switch} separates frequency, total benefit and computational cost. The same positive net gain can arise from a few large changes or frequent small changes. Here most cases tie in each roster.
''']+['']*13
    a[56]+=r'''
\paragraph{Implementing B+ with a fixed budget.}
Let $b$ be the remaining money, $C$ the current certified count and $M_P$ the best count reachable by the enhanced purchase-first reference. The following steps use only disclosed labels.
\begin{enumerate}
\item If no purchase fits, compare the reference review sequence with the best candidate bundle. Keep the sequence on a tie and end.
\item If three purchases fit, execute the next reference purchase, update $b$ and return to step 1.
\item Otherwise evaluate review bundles now. Start with the empty bundle. Try the reference review order scored once, then for each unresolved pair $j$ and sign $\sigma=\pm1$ sort eligible rows by descending positive $\sigma d_{ji}(2y_i-1)$. In each order skip rows that do not fit and score the resulting set. Break sorting ties by row index and keep the first maximizing set.
\item Evaluate both replies to each remaining reference purchase recursively, ending each branch with step 1. If the best current bundle improves $C$ and reaches $M_P$, commit to it and end. Otherwise buy the next reference row and repeat.
\end{enumerate}
'''
    a[166]+=r'''
\paragraph{Computational assistance.}
OpenAI Codex assisted with analysis scripts, diagram layout and plotting code. The plots use recorded counts and timings. We checked counts by separate implementations where specified and rebuilt the figures from the indicated tables for the main budget and switching comparisons. The exact assistant build was not recorded.
'''
    a[181]=a[181].replace('The policy endpoint','For B+ we compare terminal counts out of ten at one specified budget per case. For the earlier adaptive experiments in Supplementary Section~S16 the cumulative endpoint')
    a[286]=r'''\subsubsection{What if another reviewer disagrees?}
We tested the confirmation assumption on repeated human judgments from CIFAR-10H (Peterson et al., 2019). Of 10,000 images, 125 had different animal versus vehicle votes from the two designated workers. The small fraction at image level understates exposure across a review plan. In 290 of 468 cases B+ planned at least one review. In 25 of these 290 plans (8.6\%) a repeat vote differed, across ten panels. Multiple budgets reuse images. Recorded response times calibrate hypothetical prices (Supplementary Section~S17).

Under imposed confirmation B+ improved 162 cases and tied 306, adding 276 decisions against enhanced purchase-first. These are counterfactual counts. Separately, the original dataset classes were consistent with both B+ error limits in 390 cases. Only 377 cases passed this diagnostic and had no review conflict. Agreement cannot establish correctness, and a disagreement alone cannot tell which worker erred.
'''+a[286]
    a[312]=r'''\subsection{Practical implications for an audit}
Before allocating funds, record whether the decision concerns a count or a named comparison. For a named comparison, check inclusion at every compatible leaf. For a count, use the cheaper reference when the observed switching benefit does not justify the computation. If the review contradicts the archive, suspend release, preserve the old packet, adjudicate the disputed row and recompute with the remaining money and justified error limits. Do not carry the original pathwise guarantee across this change. If no defensible limits are available, report a sensitivity analysis and withhold unconditional certification.
'''+a[312]
    a[320]+='The repeat-label analysis uses publicly available CIFAR-10H responses. The evidence archive includes derived plan counts and the repeat protocol. Individual worker records are omitted to avoid redistributing worker-level histories.\n'
    a[322]=a[322].replace('S15','S17').replace('S2--S4','S2--S5').replace('price and timing sensitivity','price sensitivity, timing and cumulative policy contrasts')
    replace('front',r'\newtheorem{theorem}{Theorem}',r'\newtheorem{theorem}{Theorem}\newtheorem{proposition}[theorem]{Proposition}')
    for j in (99,105,156,158):
        a[j-1]=a[j-1].replace('{theorem}','{proposition}')
    for cmd in ('begin','end'):
        replace('guard18',cmd+'{theorem}',cmd+'{proposition}')
    replace('supplementary',r'\section{Policy development and alternative purchase choices}',r'''\section{Policy development and alternative purchase choices}
\subsection{Evidence behind the fixed-budget design}''')
    replace('appendix','exact includes exact zero','exact counts matches before joint testing (2,089 including 543 zeros)')
    replace('evidence','provides the matching zero counts','gives the zero counts, unchanged by joint testing')
    replace('appendix',r'E408--409b &',r'''E509c & Repeat judgments, time proxies and nested error checks (Section S17).\\
E408--409b &''')
    replace('supplementary','E430 compares','The archive study compares')
    replace('supplementary','E460 compares','The confirmation study compares')
    replace('supplementary','E466 compares','The extension compares')
    replace('supplementary','E470 times','A new split times')
    for k,v in [('E400 checks','The renewal test checks'),('E405 solves','Replanning solves'),('E393--394 concern','Local checks concern'),('E436 checks','The first test checks'),('E442 checks','The second checks'),('E442 and E449 pair','We pair'),('from E460','from the confirmation study'),('eligible E454 tasks','eligible development tasks'),('We followed E460','We followed the confirmation protocol'),('from E454','from the development study'),('E496 and E498 independently','We independently'),('E497 and E498b used','We used'),('E495 and E501c used','We used'),('E466 reused','We reused')]:
        file=d/'supplementary.tex'
        file.write_text(file.read_text().replace(k,v))
    file.write_text(re.sub(r'\bE\d{3}[bc]? (?=[a-z]+ed\b)','We ',file.read_text()))
    replace('supplementary','the first panel of E496','the first panel for seed 496')
    replace('supplementary','In the first panel for seed 496','In the first panel for seed 496')
    replace('front','Matching every affordable policy is harder.',r'In a separate replay of human annotations, repeat judgments conflicted in 25 of 290 plans involving review. Such conflicts require reassessment. Matching every affordable policy is harder.')
    replace('front','When should an auditor buy','When should an auditor buy')
    p.write_text(''.join(a))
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
