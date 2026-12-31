# RUN 526 Integrate reserved-source replay and exact named batch criterion.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E523/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    p=d/'front.tex'
    abstract="""An auditor can buy missing labels or verify existing ones. Which comparisons of area under the receiver operating characteristic curve (AUROC) will survive the remaining errors? Under confirmation, our policy B+ preserves the certified count of a purchase-first reference on every reply path. Across 39 tasks with simulated prices, it improved 31 of 468 cases and tied the rest. With changing answers, even review alone can encode densest subhypergraph optimization at a fixed AUROC margin. Yet after ranking we can score both replies to every next review in linear time per comparison for one residual error. To preserve named verdicts under one changed review and one residual error, safe batches are exactly unions of components of a reversal graph. In 240 small problems with uncertain durations, adaptive review improved on the best fixed order with flexible stopping in 222. On flagged records, a scalable extension improved fixed-margin counts on only one of three initial sources. In a separate test on three new sources it gained 37 decisions over static continuation across 408 cases but tied unrestricted selection throughout."""
    replace('front',p.read_text().splitlines()[21],abstract)
    print('words',len(abstract.split()))
    assert len(abstract.split())<200
    replace('main',r'\section{Experimental setup}',r'''\subsection{Which records must be reviewed together?}
Consider a fresh, fully labeled archive. Designate any comparisons already stable under one arbitrary error. Require their original directions to survive a batch with at most one changed answer inside and one residual error outside. Build a graph on rows. Connect two rows if flipping both reverses any designated direction.
\begin{theorem}
A fixed batch preserves all designated directions for all such answers exactly when it is a union of connected components. These components can be recovered in $O(mn)$ time after ranking, even if the graph is dense.
\end{theorem}
\begin{proof}
Single changes are harmless by assumption. A feasible two-row change is precisely a crossing pair. Thus a crossing edge witnesses failure and every failure yields a crossing edge. Absence of crossing edges is equivalent to taking whole components.

For a designated pair write $F=50d^\top y-p(n-p)$ and $b_i=50g_i+(2p-n)t_i+1$. Flipping distinct $i,j$ gives
\[
 F+b_i+b_j+2t_it_j .
\]
For each sign of $t$ present choose one representative with minimum $b$ for an original pass or maximum for an original failure. For every row test its edges to these representatives only, omitting self loops. For any true edge $ij$, replacing either endpoint by its sign representative cannot weaken reversal when the endpoints remain distinct. With different signs, connect $i$ to the representative of $j$, then to the representative of $i$, then to $j$. With identical signs the two endpoints connect through their common representative, or the edge is retained directly. Thus every omitted edge has a retained path. Taking the union over comparisons and traversing the resulting sparse graph proves the bound.
\end{proof}
The component of a requested record is the unique smallest safe batch containing it. With positive prices it is also the cheapest. This protects the terminal batch only. A partial batch can lose a named verdict and must not be released on the strength of this result. Unlike the conflict graph of Goyal (2026), vertices here are records and an edge requires joint treatment rather than excluding simultaneous reversals.

\section{Experimental setup}''')
    replace('main',r'\input{external14}',r'''\paragraph{New sources at the original margin.}
After the initial ceiling result we changed the sampling unit to disjoint 64-row panels and removed duplicate contrasts before testing three additional sources. Across 408 cases the scalable extension gained 45 decisions relative to the fixed prefix and 37 relative to static continuation. Both comparisons had positive aggregate gains on each source. Unrestricted selection tied the extension in all 408 cases. Even when branching on both replies to each additional review with prefix replies held fixed, neither method fell below the prefix on any of 1,232 terminal paths per method. Thus this test supports the choice of next row but supplies no observed advantage for the veto. These results do not reverse the original failed transfer criterion.

\paragraph{Named batches.}
On 250 synthetic panels the sparse component test agreed with exhaustive checks of all 64,000 batches. In 143 panels a proper connected component contained multiple records. We found 1,861 proper safe batches containing a row unsafe to review alone. This is a distinct requirement from preserving the aggregate count (Section S21).
\input{external14}''')
    replace('main','S1--S20','S1--S21')
    replace('supplementary',r'\end{document}',r'''\section{Additional sources and named batches}
We held the three sources below out of the initial fixed-margin and grid experiments. These are additional datasets from the same annotation study. For each, permute flagged rows with seed 525 and keep complete groups of 64. Use the S20 threshold pairs after removing duplicate rank contrasts. Align image labels by filename and Amazon entries by index. For Amazon use negative, neutral and positive codes 0, 1 and 2, retaining the archive unless at least three votes support a category. The parity target is therefore neutral versus polarized. For images retain the S20 voting and parity convention.

Draw one time vector per panel from the same generator after permutation, using equal probabilities on one and two units. Cross deadlines 4, 8 and 16. All comparisons use the original margin 0.01 and one residual error. The primary source experiment used entire flagged collections. Panels here are smaller and change both the granularity of the margin and the available contrasts. They are a separate analysis.
\begin{center}\small
\begin{tabular}{lrrrr}\toprule
Source & Panels & Prefix & Static & Protected\\\midrule
Amazon & 15 & 426 & 425 & 442\\
Caltech-256 & 36 & 798 & 801 & 804\\
ImageNet & 85 & 240 & 246 & 263\\\bottomrule
\end{tabular}
\end{center}
Totals count repeated budgets. The protected rule won, tied and lost against static continuation on 8/6/1, 4/29/3 and 14/68/3 panels respectively after summing deadlines. Each source passed the predeclared panel comparison for this follow-up. Distinct comparison counts ranged from 10 to 13, 5 to 13 and 1 to 4 respectively. The unrestricted heuristic matched protected counts, motivating a further diagnostic. Retain each actual prefix and the same duration vector, then branch recursively on both answers to the chosen row until no review fits or the policy stops. This enumerates replies to the continuation only, with no probabilistic interpretation.

For the component test draw 250 eight-row panels with four pairs, scores uniform on integers zero through three and fair archived bits (seed 5253). Protect every direction stable to a single change. Evaluate every pair flip by direct positive--negative score comparisons. Compare dense and sparse connectivity and check every candidate batch against all crossing flips. The component result assumes one change inside and at most one outside. It gives no general guarantee if two reviewed rows change.
\end{document}''')
    p=d/'highlights.txt'
    a=p.read_text().splitlines()
    a[3]='A graph identifies which records must be reviewed together to preserve verdicts.'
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
