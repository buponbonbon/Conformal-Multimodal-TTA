# RUN 545b Clarify path charges, cite classical linkage and map new evidence to S22.
# RUN 545 Integrate verified experiments, reflow method and check final vector artwork.
from pathlib import Path
import zipfile,re,sys,tempfile,shutil,subprocess as sp,fitz
from visual30 import draw
o=Path('results/E'+sys.argv[1])
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
with zipfile.ZipFile('results/E540/source.zip') as z:z.extractall(d)
draw(d)
title='Bounding the Cost of Model Audits: Certified AUROC Comparisons under a Shared Label Budget'
old='When to buy or verify labels for robust AUROC comparisons under a shared budget'
def read(n):return (d/(n+'.tex')).read_text().replace(old,title)
def put(n,s):(d/(n+'.tex')).write_text(s)
def change(n,a,b):
 s=read(n)
 assert s.count(a)==1,a
 put(n,s.replace(a,b))
abstract="""A model registry can buy missing labels or verify existing ones. Which comparisons of area under the receiver operating characteristic curve (AUROC) can it defend within budget? We distinguish the number of certified comparisons from the particular decisions a registry must preserve. For a completed archive, we alternate between finding affordable plans and proving that groups of comparisons cannot be certified together. On a reused grid of 3,888 cases, this narrowed the total gap between feasible and upper counts by 32.0\\% and identified 974 additional minimum grid budgets across 6,480 targets. Before labels are known, our switching rule preserves the certified count of a purchase-first reference whenever reviews confirm labels. Across 39 tasks with simulated prices, 18 benefited at least once. The rule improved 31 of 468 cases and tied the rest. When one review can change a label and one error can remain outside the batch, a weighted graph gives the exact worst-case cost of protecting named decisions. Budgeting separately for the highest fee and the largest loss can overstate their joint worst-case charge by a factor approaching two."""
print('words',len(abstract.split()))
assert len(abstract.split())<200
f=read('front')
put('front',f.split(r'\begin{abstract}')[0]+'\\begin{abstract}\n'+abstract+'\n\\end{abstract}'+f.split(r'\end{abstract}')[1])
change('questions','Five questions organize the analysis.',r"""Three decisions organize the audit. A registry first sets a budget for a target count, then decides when to switch from buying to checking, and finally specifies which losses it can tolerate if a label changes. The first three research questions follow these decisions. The last two test how far the answers transfer across archives and comparators.""")
change('questions','If reviews can change labels, which decisions can the auditor preserve and at what cost?', 'If a label changes, how should the auditor balance review fees against losses on specific decisions?')
s=read('questions')
put('questions',s[:s.index('The distinction between counts')]+r"""Our contributions are a two-sided test for the cost of reaching a target, a rule for replacing purchases under confirmation, and an exact calculation of review cost when different reversals carry different losses. The last result explains when the most expensive review and the most damaging error cannot occur together.
""")
change('position','We claim no priority for this observation or for bounding the label cost of a model choice. ','')
change('position','We claim neither the shared-completion principle nor the observation that disagreement sampling can leave rankings unresolved.',r"""The distinction between fixed and adjustable decisions is classical (Ben-Tal et al., 2004). Here the uncertainty is revealed by the choice of records to inspect. We ask when a common loss limit costs more than evaluating payment and harm on the same answer path.""")
change('apa-refs','1.5em Bernhardt,',r"""1.5em Ben-Tal, A., Goryashko, A., Guslitzer, E., \& Nemirovski, A. (2004). Adjustable robust solutions of uncertain linear programs. \emph{Mathematical Programming, 99}(2), 351--376. \url{https://doi.org/10.1007/s10107-003-0454-y}\par\vspace{1pt}
\par\noindent\hangindent=1.5em Bernhardt,""")
s=read('main')
lines=s.splitlines()
proofs=[]
for idx,name in [(105,'Single-comparison exchange'),(119,'Removing feedback'),(149,'Universal comparator recursion'),(156,'No constant budget multiplier'),(195,'Consistency of repeat answers'),(214,'Time required after a change'),(224,'Hypergraph construction'),(240,'Linear scoring after ranking'),(283,'Balanced realization of individual edges')]:
 assert lines[idx-1]==r'\begin{proof}',idx
 j=lines.index(r'\end{proof}',idx)
 proofs.append('\\subsection{'+name+'}\n'+'\n'.join(lines[idx-1:j+1]))
 lines[idx-1]=r'\emph{Proof.} See Supplementary Section~S23.'+str(len(proofs))+'.'
 for k in range(idx,j+1):lines[k]=''
system='\n'.join(lines[352:354])
lines[352]=lines[353]=''
s='\n'.join(lines)+'\n'
s=s.replace('The eight-row audit in Supplementary Section~S3 illustrates the difficulty.',r'Consider eight records, four of them missing labels (Supplementary Figure~S1).')
s=s.replace('We claim neither rollout nor baseline protection as a general innovation.','The comparison uses only the replies consistent with the current archive.')
s=s.replace(r'\section{Experimental setup}',Path('review/risk30.tex').read_text()+'\n'+r'\section{Experimental setup}')
s=s.replace(r'\subsubsection{When can we optimize a comparison exactly?}',r"""\subsubsection{Searching for a plan and a proof together}
For ten comparisons we can afford to examine groups of survivors. We start with the intersection of the two previous upper bounds and the best feasible count. Try candidate counts from the upper end down. A group can be eliminated by exhibiting prices for its required recoveries. If that fails, the rows selected by the price test suggest a purchase plan to check directly.

For a new necessary test use only hidden flips. In the definition of $g_i$ replace $|H|+e$ by the larger of the two hidden class sizes. Indeed, a signed change in prevalence cannot exceed that number in magnitude when only hidden records flip. Reserving the $e$ heaviest hidden rows is valid since no observed flips are used. For the implementation we allow an extra $e$ in the quadratic allowance, which preserves validity. Set $t_j$ equal to the sum of these modified weights on $H$ minus $h_j$. Set $a_{ji}$ to zero on the reserve and cap every other coefficient at $\max(0,t_j)$. With binary purchases clipping preserves necessity. Comparisons with $t_j\le0$ count for free in this test.

For each remaining candidate group, start with unit weights. Maximize weighted recovery over fractional purchases by density order. If this optimum falls below weighted demand, the group is impossible by the argument of Theorem~4. Otherwise raise weights on comparisons with unmet demand and decrease them on the others. The integer prefix of each fractional plan is affordable. Evaluate promising prefixes with the exact error model, including observed errors. Only a verified plan raises the lower endpoint. Only rejection of every group of the requested size lowers the upper endpoint. Section~S22 specifies the search and computational limits.

\subsubsection{When can we optimize a comparison exactly?}""")
s=s.replace('The larger','The larger').replace('The exact assistant build was not recorded.', 'The exact assistant build was not logged. The supplement specifies the deterministic calculations and the evidence archive provides replay code.')
s=s.replace(r'\subsection{RQ3. What survives a correction?}',r'\subsection{RQ3. What survives a correction?}')
s=s.replace(r'\input{external14}',r"""\paragraph{When jointly pricing risk matters.}
We checked Theorem~\ref{th:pathprice} on 179,901 small graph games with integer fees, loss weights and hard budgets. Enumeration verified the fixed and joint optima. The common-limit charge lay between them throughout (Section~S22). Charging loss and fees together strictly improved on the fixed solution in 25,696 cases and on the common limit in 2,232.

We then divided the 36 existing test panels into 576 blocks of 64 rows. We recomputed ranks inside each block. Each of the 16 disjoint groups of four rows in a block served in turn as the mandatory set. At margin 0.01, requiring zero loss made adaptation cheaper than fixed review in 6,815 of 9,216 groups. Allowing losses changed the choice substantially (Figure~\ref{fig:risk}). With equal weights and unit penalty, the joint criterion improved on the fixed solution in only 118 groups and on the common limit in 33. With the same total priority weight assigned in increasing order, these numbers rose to 1,535 and 416. Four permutations gave ranges of 1,388--1,482 and 343--368. These exercises use simulated priorities and repeated records. They measure sensitivity to the allocation of importance, not the value of a particular deployment.

\chart{.90}{risk}{When a registry benefits from pricing review and loss on the same path. Each point counts groups with a strictly smaller worst-case charge among 9,216 groups. Ordered weights increase with pair index and sum to ten before screening, as do equal weights. Lines connect the three tested penalties.}
\input{external14}""")
change('results18','The practical gain is concentrated in a small fraction of the grid.',r"""Thirty wins added one verdict and one added two. The reference already certified ten comparisons in 23 cases. Even after excluding these cases the win rate was only 31/445. Weighting each of the 23 data packages equally gave 0.073 additional verdicts per case (descriptive 95\% package bootstrap interval 0.039--0.114, 20,000 draws, seed 543).""")
s=s.replace('Thus avoiding one realized loss cost 33 net decisions on this grid.',r"""Thus avoiding one realized loss cost 33 net decisions on this grid. If the registry charges an additional penalty per losing case, the two observed net gains coincide at 33 verdict units. This retrospective break-even value does not estimate the future rate of corrections.""")
s=s.replace(r'\section{Conclusion and future work}',r"""\paragraph{Limits of the new analyses.}
The price search reuses the development archive. Its additional subset passes cost time exponential in the number of comparisons. We evaluate interval width, not a speedup. The weighted analysis requires stable starting decisions and restricts changes inside and outside the batch. Reversals refer to actual joint flips. A charge for each inconclusive verdict across different possible completions would require a different loss model.

\section{Conclusion and future work}""")
s=s[:s.index('The first decision in a label audit')]+r"""A registry deciding how much to spend can now identify 2,761 minimum grid budgets across 6,480 target queries on the studied archives. At 512 units, 514 of 648 cases still require intervals. Before acquisition, the benefit of switching is conditional and often small. In the confirmation study 18 of 39 tasks benefited, but only 31 of 468 cases improved.

A registry protecting specified decisions should record the consequence of each reversal. With one changed review and one residual error, a weighted graph determines which further records justify their price. The two largest charges can arise on different paths. Separate contractual limits remain appropriate when both constraints must hold independently. A prospective evaluation should record actual fees, priorities and adjudicated changes before selecting the policy.
""" + s[s.index(r'\section*{Funding}'):]
s=s.replace('S1--S21','S1--S23').replace('Figures S2--S5','Figure S1 illustrates the eight-row example. Figures S2--S5')
put('main',s)
change('evidence','Final status after joint testing. Each row partitions 648 cases into proven zero, proven positive and unresolved optima.',r'Archive status after the price search. The three segments count exact zero, exact positive and open cases from left to right. The last columns show mean interval width before and after the search, in decisions. Each budget has 648 cases.')
change('evidence','shows the final counts after joint testing.', 'shows the final counts after all refinements, including the price search below.')
change('evidence',r'For a scaling test,',r"""\paragraph{What does the extra search buy?}
Across the same cells, alternating price tests and feasible purchases reduced summed width from 3,733 to 2,540 (32.0\%). Exact counts rose from 2,175 to 2,384. At 512 units the gap fell from 1,555 to 913 (41.3\%). Better plans supplied 325 units of the reduction and tighter upper counts supplied 317. Every source contributed, but only 134 of 648 cases closed at this budget. Across all targets, 519 lower price endpoints rose and 674 feasible prices fell. We identified 2,761 minimum grid budgets, 974 more than the previous intersection. These are certification gains on archived outcomes. The prospective policy never sees these answers in advance.

For a scaling test,""")
change('rules',r'4 & Count survivors to obtain $U(B)$.',r'4 & Count survivors and tighten with the joint tests and price search when tractable to obtain $U(B)$.')
change('rules',r'5 & Return',r'5 & Propagate feasible counts forward and upper counts backward. Return')
change('apa-refs','1.5em Goyal,',r'''1.5em Gower, J. C., \& Ross, G. J. S. (1969). Minimum spanning trees and single linkage cluster analysis. \emph{Applied Statistics, 18}(1), 54--64. \url{https://doi.org/10.2307/2346439}\par\vspace{1pt}
\par\noindent\hangindent=1.5em Goyal,''')
change('appendix','E509c &',r'''E541, E544--544b & Price witnesses, independent checks and target budgets (Section S22).\\
E542--543, E544c & Weighted review, full recursion and matched priorities (Section S22).\\
E509c &''')
s=read('supplementary').replace('The 1,713 open','The 1,504 open')
s=s.replace(r'\medskip\entry{}{References}',r"""\entry{S22}{Price search and weighted review experiments}{guide22}
\entry{S23}{Proofs for the audit policies and constructions}{guide23}
\medskip\entry{}{References}""")
s=s.replace(r'\section{Policy development',system+'\n'+r'\section{Policy development')
s=s.replace(r'\section*{References}',Path('review/details30.tex').read_text()+'\n'+r'\section{Proofs for the audit policies and constructions}\label{guide23}'+'\n'+'\n'.join(proofs)+'\n'+r'\section*{References}')
put('supplementary',s)
(d/'highlights.txt').write_text("""A shared budget funds both missing labels and checks of existing labels.
The search identifies 974 more minimum grid budgets across 6,480 targets.
Switching improves 31 of 468 cases and ties the rest under confirmation.
A weighted graph prices the risk of reversing specific AUROC decisions.
Separate worst-case fees and losses can nearly double the joint charge.
""")
assert len((d/'highlights.txt').read_text().splitlines())==5 and max(map(len,(d/'highlights.txt').read_text().splitlines()))<=85
for p in d.glob('*.pdf'):
 doc=fitz.open(p);page=doc[0]
 bad=[w[4] for w in page.get_text('words',clip=fitz.INFINITE_RECT()) if w[0]<-1 or w[1]<-1 or w[2]>page.rect.width+1 or w[3]>page.rect.height+1]
 assert not bad,(p.name,bad)
 assert all(x.split()[-5]=='yes' for x in sp.check_output(['pdffonts',p],text=True).splitlines()[2:])
with zipfile.ZipFile(o/'source.zip','w',8) as z:
 for p in d.iterdir():z.write(p,p.name)
for n in ['main','supplementary']:
 r=sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=d,capture_output=True)
 log=(d/(n+'.log')).read_text()
 if r.returncode:raise ValueError(log[-1300:])
 errors=re.findall('.*(?:Overfull|undefined references|multiply defined|Missing character).*',log)
 print(n,errors[:8])
 doc=fitz.open(d/(n+'.pdf'))
 print(n,len(doc))
 shutil.copy(d/(n+'.pdf'),o)
 assert not errors
 assert not doc.metadata['author']
 text=' '.join(p.get_text() for p in doc)
 assert '??' not in text and 'arxiv' not in text.lower()
 if n=='main':assert len(doc)<=25 and 'Figure 7:' in text and 'Theorem 16.' in text and '31/445' in text
 else:
  links=doc[0].get_links()
  print('links',len(links))
  assert len(links)==27 and all('S%d.'%i in doc[l['page']].get_text() for i,l in enumerate(links[:23],1))
  assert 'References' in doc[links[23]['page']].get_text()
print('PASS 12 embedded vector figures in bounds, 27 links, main <=25 and abstract <200')
