# RUN 518 Deadline and sequential review manuscript, clean builds.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E514b/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    p=d/'front.tex'
    abstract="""When can an auditor replace purchases with verification without sacrificing robust model comparisons? We study paired differences in area under the receiver operating characteristic curve (AUROC) under missing and erroneous labels. When reviews confirm recorded labels, our policy B+ preserves the certified count of an enhanced purchase-first reference for every purchase reply. Across 39 tasks with simulated prices it improved 31 of 468 cases and tied the rest. A second problem arises when repeated reviews change labels and consume uncertain time. We derive the minimum remaining time needed to preserve a fixed review plan's count on every admissible path. In 240 small review problems, adaptive selection improved expected counts over the best fixed order with adaptive stopping in 222 cases. In a separate replay of human annotations, interrupting unfinished actions eliminated service overruns but cost 276 certifications in aggregate. Planning with half the allowance recovered 122, with a smaller gain on alternate responses. Finally, matching every affordable competitor can require buying all hidden labels even when each competitor spends only two units. These results distinguish affordable reference protection from stronger guarantees and quantify the cost of enforcing a deadline."""
    replace('front',p.read_text().splitlines()[21],abstract)
    print('words',len(abstract.split()))
    assert len(abstract.split())<200
    replace('questions','Which verdicts survive corrections, and what does it cost to update and verify their evidence?', 'Which conclusions survive repeated corrections, and how should an auditor allocate limited verification time?')
    replace('position',r'\subsection{Where the decision differs}',r'''\subsection{Where the decision differs}
Stochastic knapsack models allow correlated rewards and sizes and may permit cancellation (Gupta et al., 2011). Robust policy optimization can protect baseline return under model uncertainty (Chow et al., 2015). Here a changed answer can destroy a certificate. We require the terminal count to cover a reference evaluated on the same latent answers, even if those answers remain unseen. This condition differs from improving mean return. Our contribution is the specialization to shared audit replies and a computable remaining-time requirement. We use established finite-horizon recursion and make no general priority claim for constrained planning.
''')
    t=r'\par\noindent\hangindent=1.5em '
    for key,ref in [('Cicalese,',r'Chow, Y., Petrik, M., \& Ghavamzadeh, M. (2015). \emph{Robust policy optimization with baseline guarantees}. arXiv. \url{https://arxiv.org/abs/1506.04514}'),('Hanley,',r'Gupta, A., Krishnaswamy, R., Molinaro, M., \& Ravi, R. (2011). \emph{Approximation algorithms for correlated knapsacks and non-martingale bandits}. arXiv. \url{https://arxiv.org/abs/1102.3749}')]:
        replace('apa-refs',t+key,t+ref+r'\par\smallskip'+'\n'+t+key)
    replace('main',r'\section{Experimental setup}',r'''\subsection{How much time must remain after a changed answer?}
Now consider the review stage alone. Each visible record can be reviewed once. A world $w$ specifies at most $k$ changes, with authoritative answers on reviewed rows and a renewed error allowance on unreviewed rows. A fixed reference set $F$ yields count $C_F(w)$. At history $h$ let $\Omega_h$ contain the change patterns consistent with the answers received. The threshold for stopping is
\[
 T(h)=\max_{w\in\Omega_h} C_F(w).
\]
Let $C(h)$ be the currently certified count. A job $i$ takes a positive integer time bounded by $u_i$. Every combination of allowed times, including simultaneous maxima, is possible for each world. Duration therefore does not rule out any answer. There is no interruption in this model.

\begin{proposition}
The least remaining time for a policy that preserves the reference count on every path is zero if $C(h)\ge T(h)$. Otherwise it is
\[
 D(h)=\min_{i\ {\rm unused}}\bigl\{u_i+\max_a D(h,i,a)\bigr\},
\]
where $a$ ranges over feasible answers and an empty minimum is infinite. An action is safe at time allowance $b$ exactly when its expression inside the minimum is at most $b$.
\end{proposition}
\begin{proof}
An unseen reference answer can still determine the required count, so stopping below the threshold loses in a compatible world. If action $i$ is taken, its longest duration can coincide with the reply requiring the most subsequent time. Induction on the number of unused records gives necessity. Conversely reserve that duration and follow a feasible child policy. Any earlier completion leaves at least the required time. The same induction proves sufficiency even if later actions depend on durations.
\end{proof}
To maximize expected count, compare allowed stopping with the conditional expected continuation of each safe action, subtracting its realized duration. This uses the actual duration law only for optimization. Feasibility uses its support. Short jobs can open new choices without compromising the guarantee. With $n$ records, the number of distinct answer states is at most $\sum_{j=0}^k {n\choose j}2^{n-j}$, by choosing the changed rows and marking each other row reviewed or unseen. The expectation calculation also indexes time. This is a small-instance method. If durations have no finite upper bound and jobs cannot be interrupted, no positive-duration action with unbounded support is safe at a finite deadline.

\section{Experimental setup}''')
    replace('main',r'\input{external14}',r'''\subsubsection{Sequential corrections with uncertain durations}
We separated the value of changing the next review from the value of stopping early. Across 80 six-row panels and three deadlines, the reference was the best fixed subset affordable even at maximum durations. The adaptive policy improved 117,998 of 337,920 equally weighted scenario paths and lost none. These paths include observational duplicates. The mean gain was 0.466 decisions out of four. Of the 157,350 extra decisions summed over paths, 114,060 arose under two changes, which account for 15 of 22 change patterns.

\tabstart{tab:duration}{Mean certified counts across 80 panels. Safe selection and fixed order both protect the fixed subset on every path. The last two columns remove this constraint.}
\begin{tabular}{lrrrrrr}\toprule
Time & Fixed subset & Fixed order & Always slow & Safe selection & Time only & Unrestricted\\\midrule
4 & 2.014 & 2.146 & 2.096 & 2.221 & 2.128 & 2.288\\
6 & 2.493 & 2.791 & 2.707 & 2.995 & 2.751 & 3.073\\
8 & 2.963 & 3.438 & 3.317 & 3.651 & 3.399 & 3.674\\\bottomrule
\end{tabular}\tabend
In a secondary comparison we optimized over all 720 orders with reply-dependent stopping. Changing the next row increased expected count in 222 of 240 cells and tied in 18 (Table~\ref{tab:duration}). Safe selection also beat a policy observing only elapsed times in 229 cells, even though the latter could sacrifice individual paths. Removing protection entirely raised the mean from 2.956 to 3.012. These are exact comparisons under the stipulated law, not estimates of field performance.

\subsubsection{What does enforcing a deadline cost?}
The observed response times in Section S18 lack a contractual upper bound. We therefore tested a different protocol. Interrupt an unfinished job at the deadline and discard its answer. On the original 468 cases, this reduced B+ from 2,083 to 1,807 decisions after replacement. Planning at half the quoted allowance while retaining the same deadline yielded 1,929. On alternate worker positions the corresponding counts were 2,026, 1,820 and 1,872. The smaller plan won on 21 panels but lost on 13 in the second replay. It offers no pathwise guarantee. Both replays assume immediate cancellation and exclude processing overhead (Section S19).
\input{external14}''')
    replace('main','S1--S18','S1--S19')
    replace('main','A prospective test would','The review-only recursion shows the benefit of choosing the next row after a correction. It does not extend the purchase guarantee to interrupted plans. A prospective test would')
    replace('supplementary',r'\end{document}',r'''\section{Review order and time limits}
\paragraph{Bounded durations.}
For each NumPy seed 516 and 1516 generate 40 panels of six visible rows. Draw four pairs of score vectors independently with entries uniform on integers zero through three. Draw an archive uniformly from six-bit masks with row zero least significant. Use the main strict AUROC predicate and one residual error on unreviewed labels. Each review replaces the current entry by an authoritative value. The latent change set is uniform over all 22 subsets of size at most two. Independent durations are one or two units with equal probability. Cross deadlines 4, 6 and 8 with each panel.

For each deadline enumerate every subset fitting at two units per job. Choose the highest mean count over change sets, breaking ties by smallest mask. Protect that same subset for all comparisons requiring safety. At a terminal history, enumerate possible reference counts over consistent change sets. The primary solver rejects unsafe stopping and continuations with any infeasible child. With $q$ rows remaining, weight a terminal count by the number of consistent patterns times $2^q$. Sum over both durations and possible replies for an action, then maximize. Divide the root by 1,408. Use ascending row order and retain stopping on ties. Direct positive--negative comparisons reproduced rank-based decisions. Every selected path met the deadline and the comparator count.

Always slow optimizes with each job charged two units. Time only chooses actions and stopping without seeing labels until termination and optimizes the unconditional mean over patterns. Unrestricted uses both replies and durations. Neither of the last two enforces dominance. For the secondary order control each permutation must follow its prefix but may stop after any history satisfying the threshold. Maximize across permutations at the root. A separate vector recursion checked the time threshold against feasible states and reproduced all 240 adaptive values. Adaptive selection strictly improved over fixed order in 110 and 112 cells by seed. The improvement over the fixed subset was 74,476 and 82,874 summed decisions respectively. Seed replication does not test a new data-generating law.

\paragraph{Interruptible replay.}
Keep the S17 prices and masks. Compute purchases in B+ order, then execute the chosen reviews in increasing panel index. Review answers update the count after execution. For each job consume its recorded duration up to the remaining allowance and accept answers completed exactly at the deadline. Compare full planning with planning at half the quoted budget rounded down. Both face the same service limit of 250 ms per original budget unit. The half-budget run recomputes the plan. It is not a prefix of the full plan in general.

After examining the first replay, freeze the comparison and repeat with responses 23 and 24 for purchase and review. All images qualified. The first twenty responses still determine scores and prices. The second replay reuses images and may reuse workers. A separate shift calculation checked terminal counts throughout.
\begin{center}\small
\begin{tabular}{lrrr}\toprule
Votes & Interrupted (full/half) & Panel W/T/L & Gain\\\midrule
21,22 & 403/15 & 24/6/9 & 122\\
23,24 & 348/10 & 21/5/13 & 52\\\bottomrule
\end{tabular}
\end{center}
Interruptions count cases with unfinished plans. Wins compare half against full planning after interruption, summing over the twelve cases per panel. All 1,872 capped runs respected the simulated service limit by construction. No parallelism, communication delay or actual worker cancellation was measured.
\end{document}''')
    p=d/'highlights.txt'
    a=p.read_text().splitlines()
    a[3]='Adaptive reviews beat the best order with flexible stopping in 222 of 240 cases.'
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
