# RUN 592c Align the lead, comparator table and suspension disclosure with the referee assessment.
# RUN 592b Preserve both RQ4 subrows when editing the supplementary roadmap.
# RUN 592 Integrate independent referee corrections and audit compiled manuscripts.
import re,sys,shutil,zipfile,tempfile,fitz,subprocess as sp
from pathlib import Path
o=Path('results/E'+sys.argv[1])
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
with zipfile.ZipFile('results/E590/Review.zip') as z:
 assert z.read('source.zip')==Path('results/E589b/source.zip').read_bytes()
zipfile.ZipFile('results/E589b/source.zip').extractall(d)
def get(n):return (d/(n+'.tex')).read_text()
def put(n,s):(d/(n+'.tex')).write_text(s)
def block(s,a,b,t):
 i=s.index(a);j=s.index(b,i+len(a));return s[:i]+t+'\n'+s[j:]
abstract=r"""Waiting for a reviewer's reply can protect a model selection decision that no fixed batch of reviews can guarantee. We study comparisons of the area under the receiver operating characteristic curve (AUROC) when a registry can purchase missing labels or verify existing ones under a shared budget. For fully labeled archives, we characterize when adaptive review can preserve specified decisions despite one possible error outside the reviewed set. A polynomial algorithm finds the cheapest valid fixed batch or establishes infeasibility. With two outside errors and any fixed positive cap on changes inside the batch, minimizing worst-case cost is NP-hard for both strategies. Across 18 sources, 2,344 of 3,060 blocks contained eligible decisions. Only adaptive review was feasible in 34 of these blocks. Neither strategy was feasible in 2,032. In separate replays where both strategies were feasible by design, adaptive review reduced the sum of recorded response times for requested checks by 60.3\% for word judgments and 50.8\% for brightness judgments. These totals include suspended audits. Only 147 of 337 brightness blocks met both strategies' error limits. The feasibility test helps registries decide when to wait for replies and when to withhold certification."""
print('abstract words',len(abstract.split()));assert len(abstract.split())<200
put('front',block(get('front'),r'\begin{abstract}',r'\end{abstract}',r'\begin{abstract}'+'\n'+abstract))
s=get('main')
s=block(s,'An audit team must',r'\input{questions}',r"""A model registry must decide whether a candidate discriminates well enough to replace the incumbent. It can spend its label budget on missing outcomes or on checks of existing records. One label can affect several comparisons. A plan that settles the largest number of comparisons may still leave the replacement decision unresolved.

Consider a registry required to check two records. Should it order a third check immediately or wait for the first two replies? Suppose at most two reviewed labels can change and at most one error can remain outside the final batch. If both mandatory replies change, the third must confirm under these assumptions. Ordering all three checks together also admits a change on the third record in place of one of the first two. We show how a policy that requests the third check only after two changes can protect decisions that every fixed batch leaves exposed.

This example separates two questions for an audit manager. What can a shared budget certify when the choice of comparisons is flexible? What must the team check when a particular decision matters? We address both using a common test of the difference in area under the receiver operating characteristic curve (AUROC).""")
s=s.replace('In the example, buying rows','In the eight-record example (Supplementary Figure~S1), buying rows')
s=block(s,'Budgeted uncertainty', 'Rollout methods',r"""Budgeted uncertainty (Bertsimas \& Sim, 2004; Poss, 2013) motivates limits on label errors. Hitting sets and robust explanations (La Malfa et al., 2021; Satoh \& Uno, 2006) motivate our use of minimal reversals. Goyal (2026, Theorems 1 and 3) bounds the weight of accuracy reversals under one correction vector. Our auditor chooses one paid plan, but each certified decision must survive every permitted completion. Different completions can invalidate two certificates even if no completion reverses both decisions. Subtracting a bound on simultaneous reversals from the number of comparisons would therefore overstate the guarantee.
""")
s=block(s,'Moussa (2027)','For a Boolean',r"""The guarantee concerns a finite archive. Coverage under distribution shift (Moussa, 2027) requires a different analysis.""")
s=s.replace(r'\subsection{Protecting specified decisions}',r"""\subsection{Protecting specified decisions}
We now assume all labels are available. In this section $A$ denotes the mandatory review set. The inside cap $k$ counts changed replies and the outside cap $e$ counts errors among records left unreviewed. These disjoint limits replace the nested limits of Section~3. We first take $k=e=1$ and then allow multiple changes. Feasibility here asks whether any policy can protect the designated directions before imposing a spending limit. Where a hard budget is specified, we also require each branch to fit it.""")
s=s.replace('Suppose records 1 and 2','Return to the opening example. Suppose records 1 and 2').replace('Assume that the only inclusion-minimal reversing sets','Assume that the only inclusion-minimal reversing sets')
s=s.replace(r'\section{Experimental setup}',r"""\section{Experimental design}
We distinguish three endpoints. Archive optimization measures how tightly we can bound a certified count. Policy comparisons measure what a team can guarantee before learning the replies. Time replays measure the effort requested under recorded responses. Recorded effort alone cannot establish validity.""")
s=block(s,r'\paragraph{Computational assistance.}',r'\subsection{Data and disclosure protocol}',r'')
s=s.replace('We drew 256 stratified test rows',r'\paragraph{Transfer protocol.} We drew 256 stratified test rows')
s=s.replace(r'\section{Results and discussion}',r"""\subsection{Feasibility and effort for specified decisions}
Both studies require three mandatory reviews and allow two changes inside and one error outside. To test feasibility, we retained decisions stable to a single flip and enumerated all fixed supersets and conditional follow-ups on 12-row blocks (Section~S25). To compare effort, we required stability to two flips. Under this stronger condition a full review is always valid, so both strategies have a feasible plan. We charged the recorded duration of every requested review, including those in suspended batches. We assessed compatibility with the complete repeat vector only after choosing the requests (Section~S26).
\section{Results}""")
s=s.replace('Time measurements are paired local measurements with a warm cache.', 'Algorithm timings use paired local measurements with a warm cache.')
i=s.index(r'\paragraph{How often does adaptation');j=s.index(r'\paragraph{When jointly',i)
s=s[:i]+s[j:]
s=s.replace(r'\subsection{RQ3. What survives a correction?}',r"""\subsection{RQ3. When does waiting for a reply restore feasibility?}
Across 18 sources, 716 of 3,060 blocks had no eligible decision. Of the remaining 2,344, neither strategy could protect every designated decision in 2,032. Of the 312 blocks that admitted a valid plan, 34 across 14 sources required adaptive review. The other 278 admitted both strategies. In nine of those, adaptation strictly reduced the worst-case cost. These are retrospective counts from reused panels (Section~S25).
""")
s=s.replace('Both caps counts blocks','The last column counts blocks').replace('We then held back two further responses on the same 9,984 CIFAR-10H images.', 'We also compared two partitions of the same 9,984 CIFAR-10H images using two additional responses per image.')
s=s.replace('Repartitioning changes the rankings and the number of compulsory reviews per image.',r'Repartitioning changes the rankings and reduces the mandatory share from 25\% to 4.7\%.')
s=block(s,r'\subsection{Practical implications for an audit}',r'\subsection{Limitations}',r"""\section{Discussion}
\subsection{Choosing a review policy}
The opening example illustrates why a registry should test feasibility before setting a review budget. If no policy can protect the required decisions, additional spending alone cannot solve the problem. The registry must withhold certification or obtain evidence that justifies different error limits. When both plans are feasible, compare the potential saving with the cost of coordinating another round.

In the response replays, an additional coordination cost equivalent to 5.46 seconds per word block or 1.68 seconds per brightness block would erase the aggregate saving. In the brightness study the median block saved zero seconds. These descriptive break-even values assume the same overhead on every block (Section~S26). A team should first identify blocks where the fixed closure exceeds the mandatory set.

\subsection{Responding to a changed label}
A policy that assumes confirmation must suspend its guarantee on a changed reply. Preserve the earlier record, adjudicate the change and recompute the remaining plan. A policy designed for corrections should instead follow the branch for the observed changes while they remain within the stated limits. Withhold certification if a reply falls outside the policy or the residual error allowance cannot be justified. A cap on review fees provides no guarantee about elapsed time.
""")
s=block(s,'The analysis does not assess',r'\section*{Funding}',r"""The error limits are assumptions about the terminal batch. The response studies use proxy scores and repeated judgments. Only 147 of 337 brightness blocks satisfied both policies' limits under the observed repeats. Recorded effort does not measure adjudication quality, monetary cost or elapsed time on a live team. The same images recur across designs. A change in block size also changes the comparisons being certified.

The primary study uses two tree ensemble families. Resampling sources cannot remove dependence between related populations, and small source counts limit the precision of interval endpoints. Aggregate verdicts do not establish subgroup validity. We did not evaluate differences by sex or gender. No individual decision follows from these comparisons.

The archive search reuses development data and can enumerate exponentially many comparison groups. The polynomial feasibility test for one outside error does not settle the complexity of computing the optimal adaptive cost for variable $k$. The weighted analysis charges losses arising on the same path. A penalty for every unresolved comparison would define another objective.

\section{Conclusion}
A fixed batch can fail even when a registry can afford to review every record. Waiting for mandatory replies restored feasibility in 34 of the 312 blocks that admitted a policy and contained eligible decisions. The result depends on how many errors can remain outside the reviewed set. With one outside error the cheapest fixed batch is computable in polynomial time. With two, even strict rankings on balanced labels can encode vertex cover.

When only the count matters, the archive search identified 2,761 minimum budgets across 6,480 grid queries. Before replies were known, switching improved on the purchase-first reference in 31 of 468 confirmation cases and tied it in the rest. A prospective study should record priorities, fees, coordination time and adjudicated changes before evaluating whether the policy improves release decisions.
""")
s=s.replace('The quantitative plots are computed from recorded results.', 'The quantitative plots are computed from recorded results. AI assistance also included consistency checks and manuscript critique. The exact model build was not recorded.')
put('main',s)
q=get('questions')
q=block(q,'Three decisions',r'\begin{enumerate}',r"""The first three questions address the budget, the next action and the specific decisions at risk. The last two examine transfer and the cost of a stronger benchmark.""")
q=q[:q.index('We derive two-sided')]+r"""Our main result characterizes when adaptive review can succeed even if no fixed batch works. We also show why permitting a second outside error changes the complexity of finding a minimum-cost batch. For audits with a flexible target, we bound the cost of reaching a count and give a rule for switching from purchase to review.
"""
put('questions',q)
p=get('position').replace('Four recent preprints delimit the contribution.',r'\subsection{Certificates and acquisition costs}').replace('That objective requires a separate evaluation. ','')
p=p.replace('Maximize a count at a shared price limit & Reserve possible purchased-row errors before bounding recovery from spending.', 'Certify a count or protect specified decisions & A common budget limits purchases and checks. When labels change, waiting for replies can restore feasibility.')
put('position',p)
s=get('supplementary')
s=block(s,'RQ3 &','RQ4a &',r"""RQ3 & Section S25 tests feasibility on 3,060 blocks. Section S26 compares effort on blocks with a feasible fixed plan. & Error limits apply to the final batch. A time saving alone cannot certify a decision.\\ """.rstrip())
s=s.replace(r'\subsection{Additional controls that missed their targets}',r"""\subsection{Sensitivity to the reply and coordination costs}
For each block we also charged the most expensive allowed adaptive branch using the recorded durations, even if that branch was not taken. Summing these maxima gave 297.136 seconds versus 443.266 for fixed review on words, and 827.095 versus 1,114.106 on brightness. These are reductions of 33.0\% and 25.8\% on the observed time vectors. Future response times can differ.

For a constant additional charge per adaptive block, divide the total time saved on the realized branches by the number of blocks. For words this gives $(443.266-175.834)/49$ seconds. For brightness it gives $(1114.106-547.965)/337$. The median block saved 7.593 and 0 seconds respectively. This post hoc calculation includes suspensions and is not an estimate of actual overhead. The evidence archive includes per-block times and cap indicators for both image partitions.

\subsection{Additional controls that missed their targets}""")
put('supplementary',s)
(d/'highlights.txt').write_text("""Waiting for a reply can protect decisions that no fixed batch can preserve.
With one outside error, a closure rule finds the cheapest valid fixed batch.
Two outside errors make both cost problems NP-hard on balanced rankings.
Only adaptive review worked in 34 blocks across 14 sources.
Brightness judgments had lower total review time but zero median block savings.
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
