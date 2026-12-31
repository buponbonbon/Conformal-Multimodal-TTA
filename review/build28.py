# RUN 523 Compile adaptive hardness and multi-margin audit revision.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E518/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    p=d/'front.tex'
    abstract="""An auditor can buy missing labels or verify existing ones. Which comparisons of area under the receiver operating characteristic curve (AUROC) will survive the remaining errors? Under confirmation, our policy B+ preserves the number of certified decisions of a purchase-first reference on every reply path. It improved 31 of 468 cases and tied the rest on 39 tasks with simulated prices. When reviews can change labels, we show that even the review-only problem contains densest subhypergraph optimization at a fixed AUROC margin. Nevertheless, with one residual error we can evaluate both replies to every possible next review in linear time per comparison after ranking. Under bounded random durations, adaptive review beat the best fixed order with flexible stopping in 222 of 240 small problems. With human vote data, a scalable extension improved counts at the primary margin on only one of three sources. A secondary analysis reduced uncertainty across margins on five sources, with widely varying gains. Separately, protecting against every affordable competitor can require buying all hidden labels even when each competitor spends only two units."""
    replace('front',p.read_text().splitlines()[21],abstract)
    print('words',len(abstract.split()))
    assert len(abstract.split())<200
    t=r'\par\noindent\hangindent=1.5em '
    for key,ref in [('Chow,',r'Chlamtáč, E., Dinitz, M., Konrad, C., Kortsarz, G., \& Rabanca, G. (2018). The densest $k$-subhypergraph problem. \emph{SIAM Journal on Discrete Mathematics}, 32, 1458--1477. \url{https://doi.org/10.1137/16M1096402}'),('Olson,',r'Northcutt, C. G., Athalye, A., \& Mueller, J. (2021). \emph{Pervasive label errors in test sets destabilize machine learning benchmarks}. arXiv. \url{https://arxiv.org/abs/2103.14749}')]:
        replace('apa-refs',t+key,t+ref+r'\par\smallskip'+'\n'+t+key)
    replace('position','Stochastic knapsack models',r'''Northcutt et al. (2021) document how test label errors affect rankings. We reuse their worker votes for a conditional audit of flagged records. A separate connection is to selecting vertices to contain as many hyperedges as possible (Chlamtáč et al., 2018). We show how strict paired rankings can realize these set requirements even if the auditor can adapt to changed answers. The hardness of the underlying graph problem is established. The issue here is whether AUROC geometry permits the reduction.

Stochastic knapsack models''')
    replace('main',r'\section{Experimental setup}',r'''\subsection{Why an exact adaptive review policy is difficult}
Consider the maximum guaranteed count over review policies with a deadline of $q$ unit jobs. All rows are visible. Up to two reviews may change their labels. Reviewed answers are authoritative and one unreviewed row may be wrong. The zero-change path is admissible.
\begin{theorem}
For every hypergraph with $v\ge1$ vertices and nonempty edges there is an instance on $6v+2$ rows, with strict rankings and margin 0.01, whose optimal guaranteed count equals the largest number of edges contained in at most $q$ vertices. A static policy attains that value on the constructed family.
\end{theorem}
\begin{proof}
Start with $v$ vertex rows and $L=5v$ padding rows labeled zero and two sentinels labeled one. For an edge of size $h$, place its vertices followed by all padding rows in consecutive ascending ranks in the second model. In the first model move the edge block above the padding block, preserving internal orders. All other ranks agree. The doubled rank contrast is $2L$ on the edge, $-2h$ on the padding and zero elsewhere.

At most three bits differ from the original archive after reviews and a residual error. Hence $p\le5$. With no positive vertex in the edge the contrast sum is nonpositive. With any positive vertex in it the sum is at least $2L-6h\ge4v$. Thus $50d^\top z>p(n-p)$ since $5(6v+2)<200v$. The predicate is precisely the disjunction of the edge labels throughout this neighborhood.

Reviewing all vertices of a contained edge determines that disjunction on every reply path. Conversely, on the all-confirming path every uncovered edge still admits both the unchanged archive and a single positive flip at a missing vertex. Padding reviews cannot help. The vertex rows queried on that path therefore witness the upper bound.
\end{proof}
Taking graph edges and target $\binom q2$ gives NP-hardness by Clique for $2\le q\le v$. Any polynomial policy with an efficiently executable confirmation path and a guaranteed approximation ratio transfers that ratio to the induced-edge problem. This does not assert a particular inapproximability threshold. The construction is deliberately imbalanced.

For arbitrary data the confirming path also gives an exact upper bound computation for small $m$. For each comparison collect all rows whose single flip reverses its decision. By Theorem 1, under confirmation a comparison is certified exactly when this set is reviewed in full. Enumerate the $2^m$ subfamilies and maximize cardinality subject to union size at most $q$. This yields the confirmation optimum and bounds adaptive worst-case counts from above. Equality outside the construction is not assumed.

\subsection{Scoring all next reviews without enumerating pairs}
For fully observed data let $t_i=1-2y_i$ and $g_i=d_i t_i$ for one comparison. After reviewing an unused row $i$, a reply with change indicator $a$ gives rank sum $d^\top y+a g_i$ and positive count $p+a t_i$. The remaining errors must exclude $i$.
\begin{proposition}
After ranking, both answers for all next rows can be scored in $O(mn)$ time for one residual error. With $e$ residual errors a sorting implementation takes $O(mn(\log n+(e+1)^2))$ time.
\end{proposition}
\begin{proof}
For one error, retain the two least and two greatest contributions $g$ in each sign group of $t$, with their indices. Excluding a candidate removes at most one entry. For each answer compare no flip and the remaining extrema in each nonempty group, using its updated positive count. This gives both exact endpoints since the denominator is fixed within a group.

More generally sort contributions within each group. For $j$ flips take the first $j$ entries. If $i$ is among them, replace its contribution by entry $j+1$, skipping impossible sizes. Prefix sums give constant work per query. Reverse the order for maxima. Enumerating the two group sizes with sum at most $e$ proves the bound. Equal entries are interchangeable.
\end{proof}
For signed margins $\ell/K$ with $-K\le\ell<K$, let $l,h$ be the minimum and maximum possible AUROC differences, assigning zero difference to single-class completions for this secondary analysis. The number of unresolved thresholds is exactly $\lceil Kh\rceil-\lceil Kl\rceil$ because $l\le\ell/K<h$. Thus the same time bounds cover an entire grid in unit-cost arithmetic. We compute the ceilings by integer division.

A scalable policy first executes a fixed reference set. Spend spare time only when a job fits at maximum duration and each possible answer preserves at least the realized reference count. For grid protection require this separately for the sum of certified thresholds. Choose by summed scores of the two answers, without estimating a reply probability. Induction over accepted actions proves both floors after any number of changes under the stated renewal convention. This protects aggregate counts, not individual comparisons. It can reject an initially harmful move that a later action would repair. It is not an exact solver for the preceding adaptive problem.
\section{Experimental setup}''')
    replace('main',r'\input{external14}',r'''\subsubsection{Scaling and transfer to flagged records}
On random panels the one-error fixed-margin scan agreed with explicit pair enumeration at all four sizes. At 4,096 rows and 16 comparisons, one scan took a median 2.44 ms. The median paired speed ratio against the quadratic NumPy implementation was 1,120. This measures one decision step after ranking. Only three of 30 cases improved at that size, gaining four decisions in total.

We then used the flagged examples and worker votes of Northcutt et al. (2021). Under the primary 0.01 margin the reference already certified all 19 entries on MNIST and IMDb. On 20 Newsgroups the extension gained 146 decisions over 80 simulated schedules and tied the unrestricted heuristic throughout. The required improvement on two of three sources failed. We therefore retain B+ for the original purchase decision and report the extension separately.

\tabstart{tab:width}{Secondary analysis after the ceiling result. Reduction in unresolved grid entries relative to the fixed prefix, pooled over 80 schedules per source. The last column compares protected selection with continuing the static order.}
\begin{tabular}{lrrrr}\toprule
Source & Rows & Distinct contrasts & Reduction & Wins/ties/losses\\\midrule
MNIST & 100 & 18 & 3.78\% & 70/3/7\\
20 Newsgroups & 93 & 18 & 4.24\% & 72/6/2\\
IMDb & 1,310 & 7 & 0.24\% & 28/25/27\\
CIFAR-10 & 275 & 6 & 6.04\% & 71/9/0\\
CIFAR-100 & 2,235 & 19 & 0.05\% & 27/38/15\\\bottomrule
\end{tabular}\tabend
We added two reserved collections and examined signed thresholds with $K=100{,}000$ (Table~\ref{tab:width}). Relative to continuing the static order, total grid coverage improved on four sources but fell on IMDb. Relative to unrestricted selection the protected rule lost 549 grid entries in aggregate. Unrestricted selection violated at least one reference floor in 17 cases on 20 Newsgroups. Removing duplicate contrasts and allowing three or five residual errors preserved a positive aggregate grid gain over static continuation in all ten source--cap combinations. The reductions on CIFAR-100 were small. Thresholds and repeated time schedules are not independent replications (Section S20).
\input{external14}''')
    replace('main','S1--S19','S1--S20')
    replace('main','the margin is 0.01.','the primary margin is 0.01.')
    replace('main','The correction study treats a single authoritative change','The initial correction study treats a single authoritative change')
    replace('main','The comparison of compatible leaves allows', 'The review problem contains arbitrary induced-edge objectives even with strict ranks. Fast conditional scoring makes a conservative extension practical, although its additional fixed-margin yield depended strongly on the source. The comparison of compatible leaves allows')
    replace('main','The repeat-label analysis uses','The flagged-record study uses public aggregate votes, scores and labels from Northcutt et al. (2021). Source hashes and retrieval code are included. The repeat-label analysis uses')
    replace('supplementary',r'\end{document}',r'''\section{Complexity and scalable review checks}
\paragraph{Reduction and implementation.}
For one through six vertices enumerate every nonempty edge and all masks of at most three changes. Direct positive--negative comparisons matched the disjunction on 803,613 predicates. For three vertices enumerate all 128 edge families and budgets zero through three. Independent backward induction allowing reviews of every row matched induced counts in all 512 games. A separate confirmation check used all 1,024 graphs on five vertices and 32 subsets. Random tied panels gave 1,730 direct reply checks. The grid implementation matched 1,414 direct checks. With residual allowances one, three and five a further 3,330 state or reply tests matched exhaustive completions.

\paragraph{Scaling.}
Seeds 521 through 530 generate independent continuous scores, fair binary archives, fair one- or two-unit durations and independent changes with probability 0.05. For each size use 16 pairs and deadlines 8, 16 and 32. Compare one explicit quadratic pass against the mean of five warm linear passes on the initial state. Median paired speed ratios at 128, 512, 1,024 and 4,096 rows were 26, 167, 285 and 1,120 after rounding. Aggregate count gains were 16, 11, 5 and 4. At 4,096 rows median grid times in a separate five-run check were 8.48 ms for the specialized method and 18.17, 34.41 and 55.55 ms for the sorting method with one, three and five errors. Times exclude ranking and data loading.

\paragraph{External protocol.}
Use all flagged rows in the five named collections at \url{https://github.com/cleanlab/label-errors}. Align IMDb by file name and the others by row ID. Replace the archived class with the suggested class if at least three workers selected the suggestion. Otherwise retain the archive, including ambiguous cases. Use odd versus even class index, with positive sentiment coded one. The resulting binary changes number 5, 15, 173, 6 and 188 in table order. This vote rule defines simulated replies, not ground truth. The residual caps are conditional assumptions. They have not been verified against actual error rates. The selected examples do not represent the full benchmarks.

Compare the summed odd-class probability against its thresholded version at each cutoff from 0.05 through 0.95 in steps of 0.05. These are transformations of one model. Some yield identical contrasts, counted with multiplicity in the first analysis. At each deadline 8, 16, 32 or 64, first review half as many rows as time units. Rank by the number of single-flip reversals, breaking ties by summed absolute contrasts then row index. Draw fair independent durations of one or two units with seeds 522 through 541. At each extension reserve two units, update the record after each reply and stop when no safe action fits. Score actions by the sum of certified counts across both replies. Break fixed-margin ties by current reversal membership, absolute contrast sum and index. For the grid use certified grid counts and omit reversal membership from tie breaking. Static continuation retains the initial order. Unrestricted selection removes the veto. Both controls respect the same deadline.

The grid analysis followed the primary result. CIFAR-10 and CIFAR-100 were reserved for this comparison. CIFAR-10 images may overlap earlier human annotation experiments. The two caps in the sensitivity check use unique contrast vectors, the same initial one-error order recomputed on those contrasts and seeds 522 through 526. A separate sorted-prefix solver reproduced 600 terminal results. Replays use observed votes and simulated service times. No worker payment or field timing is inferred.
\end{document}''')
    p=d/'highlights.txt'
    a=p.read_text().splitlines()
    a[4]='With one residual error, all next reviews can be scored in linear time per pair.'
    p.write_text('\n'.join(a)+'\n')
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
