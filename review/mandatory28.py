# RUN 529 Final manuscript with exact mandatory review costs and strict adaptivity gap.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E526/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    p=d/'front.tex'
    abstract="""An auditor can buy missing labels or verify existing ones. Which comparisons of area under the receiver operating characteristic curve (AUROC) survive the remaining errors? Under confirmation, our policy B+ preserves the certified count of a purchase-first reference on every reply path. Across 39 tasks with simulated prices it improved 31 of 468 cases and tied the rest. With changing answers, maximizing the guaranteed count can encode densest subhypergraph optimization. Preserving specified verdicts instead gives an exact graph rule under one changed review and one residual error. A fixed batch must contain whole connected components, whereas an adaptive policy need only complete the neighborhood of a changed mandatory record. In strict rankings this can reduce worst-case cost from all records to two. After ranking, scoring both replies to every next review takes linear time per comparison for one residual error. On flagged records, a scalable extension improved fixed-margin counts on only one of three initial sources. On three additional sources it gained 37 decisions over static continuation across 408 cases but tied unrestricted selection throughout."""
    replace('front',p.read_text().splitlines()[21],abstract)
    print('words',len(abstract.split()))
    assert len(abstract.split())<200
    replace('main',r'\section{Experimental setup}',r'''\subsection{The price of requiring particular records}
A registry may require review of a nonempty set $A$ before releasing specified decisions. Keep the same initially stable directions and error limits as in the preceding graph result. For positive prices write $c(S)=\sum_{i\in S}c_i$ and let $N(i)$ denote neighbors in the full reversal graph. The sparse subgraph preserves components but need not preserve these neighborhoods.

\begin{theorem}
The minimum worst-case expenditure to review $A$ and preserve every designated direction at termination is
\[
 B_{\rm adaptive}=\max_{i\in A} c(A\cup N(i)).
\]
The minimum fixed expenditure is the cost of all components intersecting $A$. Their ratio (fixed over adaptive) is unbounded even with unit prices and a single comparison per leaf of a star.
\end{theorem}
\begin{proof}
For each $i\in A$, let only that review change its answer. Every neighbor outside the final plan would allow a residual flip reversing a protected direction. Thus the plan must include $A\cup N(i)$ on this path. Conversely, review $A$ first. If all answers confirm, stop. If $i$ changes, complete exactly its missing neighbors. All further reviews must confirm. No remaining single flip can combine with $i$ to reverse a designated direction. The fixed cost follows from component closure.

For $n\ge3$ take a center row labeled one and $n-1$ leaves labeled zero. For each leaf use two strict rankings. The second places the center last in ascending order and the leaf first. The first interchanges these two positions only. The doubled contrast is $2(n-1)$ at the leaf and its negative at the center. The original predicate and all single flips fail, using the single-class convention. Among double flips only changing the center and this leaf passes, with AUROC difference one. Hence the reversal graph is a star. With one mandatory leaf the fixed batch costs $n$ and adaptive review costs two.
\end{proof}
This separation concerns preserving specified decisions after compulsory reviews. It does not compare against the best affordable competing policy. General adaptivity gaps in Boolean evaluation are known (Hellerstein et al., 2022). Here the same paired ranks generate both the graph and the two exact costs.

For completeness, if the initial directions tolerate $e\ge1$ errors and at most one reviewed answer changes, replace $N(i)$ by a minimum-cost set outside $A$ hitting every $D\setminus\{i\}$ for a reversing set $D$ of size $e+1$ with $D\cap A=\{i\}$. Indeed, after change $i$, any reversal must use exactly $e$ additional errors, all outside the terminal review set. Each such set must be hit on the path with change $i$. Reviewing $A$ first and then a minimum hitting set attains this bound. This characterization does not imply efficient enumeration for unrestricted $e$.
\section{Experimental setup}''')
    replace('main','This is a distinct requirement from preserving the aggregate count (Section S21).','The adaptive cost formula also matched all 65,408 small graph games, with strict savings in 27,648. These are exhaustive graph checks, not frequencies in benchmark populations (Section S21).')
    replace('main','The review problem contains arbitrary induced-edge objectives even with strict ranks.', 'The review problem contains arbitrary induced-edge objectives even with strict ranks. When particular records are compulsory, reacting to one changed answer can reduce the required work from a whole component to the affected neighborhood.')
    replace('supplementary',r'\end{document}',r'''\paragraph{Mandatory sets.}
Enumerate every simple graph on four and five vertices, all nonempty mandatory sets, and both unit and increasing prices $c_i=i$ for one-based indices. For a fixed batch enumerate every superset of the mandatory set and discard any with a crossing edge. For adaptation store reviewed rows and the changed row, if any. Permit stopping only when all mandatory records are reviewed and no edge from a changed row reaches an unseen record. Otherwise minimize over unused rows, adding the price to the maximum remaining cost over confirmation and, if still possible, change. The 1,920 four-vertex games and 63,488 five-vertex games all matched the formula. Strict savings occurred in 528 and 27,120 respectively. These checks allow arbitrary graphs without assuming all arise from a single archive. Separately, direct positive--negative pair counts for the strict star construction at 3, 4, 8, 16, 32 and 64 vertices matched all 149,863 predicates with up to two flipped bits. The larger error allowance characterization in the main text is analytical only.
\end{document}''')
    p=d/'highlights.txt'
    lines=p.read_text().splitlines()
    lines[2]='One mandatory review can require a full batch but just two adaptive checks.'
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
