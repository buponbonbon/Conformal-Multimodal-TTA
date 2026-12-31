# RUN 514b Correct inherited S15 range and shorten abstract.
# RUN 514 Build revised six-question manuscript and check both PDFs.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E510b/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    replace('position','The metadata describe zero-margin reversals on synthetic data. Algorithmic equivalence remains open.', 'One correction vector drives weighted accuracy reversals. Here one paid plan supports separate worst cases for paired AUROC.')
    p=d/'main.tex'
    a=p.read_text()
    start=a.index('The repository description of Goyal')
    end=a.index('Our test combines',start)
    a=a[:start]+r'''Goyal (2026, Theorems 1 and 3) studies binary predictions, a fixed order and weighted accuracy reversals. The error budget limits changes to flagged labels. A finite representative list allows tolerances in margin and reversal weight. A conflict graph excludes pairs of reversals that cannot occur under one correction vector. The general margin is adjustable even though the synthetic check uses zero. We share the concern that individually feasible events may be incompatible. The shared variable differs. Goyal maximizes the weight reversed by one correction. We select one affordable action plan, then count comparisons whose decisions each survive all permitted completions. Two distinct completions can invalidate two certificates even if no completion reverses both decisions. Consequently a bound on simultaneous reversal weight cannot simply be subtracted from the portfolio size to obtain the certified count. '''+a[end:]
    p.write_text(a)
    replace('main',r'\section{Experimental setup}',r'''\subsection{When repeat answers change the archive}
A second opinion may change the label used for the audit. We now freeze each terminal review plan before disclosing repeat answers. Replace the reviewed entries by their replies and reapply the same residual caps to this updated record. This is a renewal convention. The new label need not be correct. An auditor must justify the residual limits separately.

Consider a proposed review set $A$ at a B+ switch and one enhanced purchase-first leaf with review set $D$. A repeat answer for a given row is common to both plans. Allow at most $k$ changed answers on each plan. Write $C_A(F)$ for the terminal certified count when precisely the rows in $F$ change on $A$, and similarly for $D$ with the purchase replies of this leaf. Let $I=A\cap D$. For $W\subseteq I$ with $|W|\le k$ define
\[
 L_A(W)=\min_{U\subseteq A\setminus D,\ |U|\le k-|W|} C_A(W\cup U).
\]
Define $H_D(W)$ by exchanging $A,D$ and maximizing instead.
\begin{proposition}
For fixed terminal plans the exact worst count difference at this leaf is
$\min_{W\subseteq I,\ |W|\le k}\{L_A(W)-H_D(W)\}$.
A switch preserves the count for all admitted replies exactly when this quantity is nonnegative at every reference leaf.
\end{proposition}
\begin{proof}
Any common answer vector fixes $W$ on the intersection. The private changes then belong to disjoint sets and each plan has its own remaining allowance. Hence the two extremizers can be combined into one answer vector by leaving unused rows unchanged. Conversely every admissible vector gives a difference at least as large as the corresponding conditional minimum. Taking the least over shared answers and leaves proves both claims. Until a switch, the purchase history is identical to that of the reference.
\end{proof}
For $k=1$ the test needs at most $2+|A|+|D|$ count evaluations per leaf. A shared flip is scored once per plan. Private flips enter separate extrema only when no shared row changes. For identical plans with counts varying between zero and one across replies, independent extrema would incorrectly indicate a possible loss of one. A single global allowance across the union would require allocating the residual allowance between the private sets. Review choices that react to earlier repeat answers also need a different test.

\section{Experimental setup}''')
    replace('main',r'\subsection{Limitations}',r'''\paragraph{Scope of the guarantee.}
The predeclared price controls feasibility. Actual response durations are observed afterwards and cannot be inferred from a count guarantee. A hard time deadline requires a separate stopping rule. For a frozen review batch the shared-answer test applies only within its declared change allowance.
\subsection{Limitations}''')
    replace('main',r'\subsection{RQ6.',r'''\subsubsection*{Repeat answers under a frozen review plan}
On the same CIFAR-10H grid we replaced reviewed labels by the second responses. We assessed B+ and a variant that vetoes a proposed switch if the shared-answer test fails for $k=1$. After a veto the variant follows the next reference action and may test again. This stress test under RQ3 reuses Section S17 data. It is separate from the small authoritative correction game.

All three policies encountered at most one change per plan. Ordinary B+ won 160 cases, tied 307 and lost one against enhanced purchase-first. The variant won 132, tied 336 and lost none, gaining 240 decisions versus 273 for B+. Thus avoiding one realized loss cost 33 net decisions on this grid. The motivation for the variant is a requirement to protect every admitted path. We retain ordinary B+ for confirmation.

Summed recorded durations exceeded the proxy allowance in 403 of 468 cases for the variant and 406 for the reference. The variant met its quoted price throughout but its median realized to quoted budget ratio was 1.124. Section S18 gives the failed switch and timing protocol.
\subsection{RQ6.''')
    # Keep the correction result inside RQ3.
    p=d/'main.tex'
    a=p.read_text()
    i=a.index(r'\subsubsection*{Repeat answers')
    j=a.index(r'\subsection{RQ6.')
    moved=a[i:j]
    p.write_text((a[:i]+a[j:]).replace(r'\input{external14}',moved.replace(r'\subsubsection*',r'\subsubsection')+r'\input{external14}'))
    replace('main','S1--S15','S1--S18')
    replace('supplementary',r'\end{document}',r'''\section{Shared repeat answers and observed time}
Keep the S17 ordering and masks. Commit to the review set before replacing answers. For each switch proposed by B+, first check the unchanged-label criterion and then compare against enhanced purchase-first with both possible replies at each remaining purchase. Stop testing a proposal on the first failing leaf. We rejected 38 of 173 proposals. The 555 evaluated leaf masks matched direct runs of the reference from the root with the corresponding replies. A separate shift calculation reproduced all three policies' terminal counts after replacement.

\begin{center}\small
\begin{tabular}{rrrrr}\toprule
Scale & Wins & Gain & Over time & Cases\\\midrule
16 & 28 & 49 & 88 & 117\\
32 & 31 & 57 & 98 & 117\\
48 & 33 & 59 & 105 & 117\\
64 & 40 & 75 & 112 & 117\\\bottomrule
\end{tabular}
\end{center}
Wins and net gain compare the variant with enhanced purchase-first after replacement. Over time counts variant plans where the sum of observed milliseconds for worker position 21 on purchased images and 22 on reviewed images exceeded 250 times the budget. These times never inform the choice. They measure response effort, excluding coordination and adjudication. The two positions correspond to separate workers on each image. Neither was instructed to verify a displayed record. Ordinary B+ also exceeded this allowance in 403 cases. The reference, B+ and variant encountered changed answers in 19, 25 and 24 cases respectively.

In zero-based panel 7 with $(e,r)=(5,0)$ and scale 48, both original plans certified two decisions under confirmation. A single changed review reduced B+ to one while the reference retained two. The variant rejected the proposal and retained two. Its observed time was 79,386 ms against a 72,000 ms allowance. No claim about which worker was right follows from this example.

For an algebra check, seed 513 generated 200 pairs of subsets of eight rows by independent fair bits. For each plan we assigned uniform integer counts from zero to ten independently to each subset of up to two changes. For $k=0,1,2$ we filtered all 256 shared answer vectors by both limits. All 600 minimum gaps matched the factorization. It accepted seven cases rejected by independent extrema. Checking unchanged answers alone admitted 232 unsafe cases. Arbitrary count tables test the algebra only and need not arise from rankings.
\end{document}''')
    replace('front','In a separate replay of human annotations, repeat judgments conflicted in 25 of 290 plans involving review. Such conflicts require reassessment.', 'In a separate replay of human annotations, B+ lost once after label changes. A shared-answer test protected against one change per frozen plan, improving 132 of 468 cases without loss. Recorded response times exceeded the proxy budget in 403 cases.')
    replace('front',' The results help auditors decide which guarantee they can afford before collecting labels.','')
    replace('main','Figures S2--S4 show price and timing sensitivity.', 'Figures S2--S5 show price sensitivity, timing and cumulative policy contrasts.')
    p=d/'highlights.txt'
    lines=p.read_text().splitlines()
    lines[0]='Under confirmation, B+ preserves the certified count of a purchase-first policy.'
    lines[3]='A shared-answer test protects frozen plans against a changed review label.'
    p.write_text('\n'.join(lines)+'\n')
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
