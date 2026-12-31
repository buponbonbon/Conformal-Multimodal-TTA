# RUN 477 Reflow S10 and check last pages after visual review.
# RUN 476 Promote B+ explicitly, short abstract and independent checks in both manuscripts.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E472/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    abstract=Path('review/abstract20.txt').read_text().strip()
    assert len(abstract.split())<200
    old=(d/'front.tex').read_text().split(r'\begin{abstract}')[1].split(r'\end{abstract}')[0]
    replace('front',old,'\n'+abstract+'\n')
    replace('questions','The principal contribution is',r'''Our main acquisition policy, B+, compares verification with continued purchases under the same terminal review search. Its guarantee concerns the number of certified decisions. For a completed archive, our contribution is''')
    replace('results18','B is preferable when losses relative to this reference are unacceptable.','This guarantee for B is specific to the original reference.')
    replace('guard18','We call this guarded policy B.',r'''We call this initial policy B. Our main policy B+ applies the same terminal bundle search to the reference at every simulated leaf. In particular, if $T$ denotes the original terminal review sequence and $R^*$ the highest-count bundle among the candidates, B+ uses $\max(C_T,C_{R^*})$ at that leaf. It takes the maximum of these values across replies before accepting an early switch. Consequently the comparator has access to the same terminal review options. Neither policy searches all possible review subsets on large inputs.''')
    replace('main',r'\subsection{RQ3.',r'''\paragraph{Independent checks of the switching rule.}
A direct pair-count implementation checked all 2,304 reply paths on 24 new synthetic panels. It found no discrepancy in the terminal counts or in the classification of 2,042 affordable review subsets. On two further benchmark tasks, B+ improved nine of 72 cases and tied the rest (Supplementary Section~S10). These checks test the implementation and add two task examples. They do not estimate population prevalence.

\subsection{RQ3.''')
    replace('main','S1--S9','S1--S10')
    replace('supplementary',r'\end{document}',r'''\section{Independent score checks and additional tasks}
E474 froze B+ and enhanced purchase-first before evaluating two scikit-learn datasets outside the two policy rosters. We used the supplied Wisconsin diagnostic breast cancer target and the parity of the handwritten digit (odd positive). The former is a ranking benchmark with no clinical inference. The latter is a constructed binary task. Using seeds 2001, 2002 and 2003 for splitting, fitting and disclosure, we retained the mixed prices and twelve cases per split from E460. Each split used 256 test rows, 179 initially visible labels and ten paired comparisons. A second bound computation checked terminal counts. No plan exceeded its budget.

\tabstart{tab:check20}{Additional checks against enhanced purchase-first. Each row sums certified decisions over twelve cases, with ten comparisons per case.}
\begin{tabular}{@{}lrrrr@{}}\toprule
Task & Seed & Purchase-first & B+ & Difference\\\midrule
Wisconsin & 2001 & 28 & 30 & 2\\
Wisconsin & 2002 & 29 & 31 & 2\\
Wisconsin & 2003 & 17 & 17 & 0\\
Digit parity & 2001 & 38 & 40 & 2\\
Digit parity & 2002 & 43 & 44 & 1\\
Digit parity & 2003 & 42 & 44 & 2\\\bottomrule
\end{tabular}\tabend

E475 generated 24 seven-row panels with four paired rankings, integer scores from zero to three, four observed labels and prices from one to four (seed 475). We crossed budgets one through six with error caps $(1,0)$ and $(2,1)$. For each of 288 starting states we evaluated all eight assignments of the three hidden records. For each terminal plan we screened all 128 binary label vectors against both error limits. We computed the margin decision directly by comparing each positive score with each negative score, giving half credit for ties. This enumeration shares the policy implementation but uses no rank-sum identity to compute the reference counts.

B+ gained on 150 paths and tied on 2,154. At each starting state we also tested every affordable subset of the four observed records for immediate verification. Direct comparison with every realized reference path identified 1,161 safe choices and 881 unsafe choices. The maximum computed by the policy matched the largest independently counted reference outcome at every root. No unsafe choice passed and no safe choice failed the count criterion. This exhaustive root check includes states where B+ would defer testing until fewer purchases remain. It checks the mathematical criterion separately from the operational depth limit.
\FloatBarrier
\end{document}''')
    p=d/'supplementary.tex'
    s=p.read_text()
    head,tail=s.split(r'\section{Independent score')
    head=head.rstrip().removesuffix(r'\FloatBarrier')
    table=tail[tail.index(r'\tabstart{tab:check20}'):tail.index(r'\tabend')+7]
    p.write_text(head+'\n'+table+'\n'+r'\raggedbottom\section{Independent score'+tail.replace(table,''))
    print('abstract',len(abstract.split()))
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
