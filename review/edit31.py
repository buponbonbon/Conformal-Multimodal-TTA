# RUN 551b Clarify eligible denominator, add a worked scheduling decision and balance the title.
# RUN 551 Integrate operational screen and observed-time evidence with direct competing works.
from pathlib import Path
import zipfile,sys,tempfile,subprocess as sp,re,fitz,shutil,pandas as pd
o=Path('results/E'+sys.argv[1])
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
zipfile.ZipFile('results/E545b/source.zip').extractall(d)
def change(name,a,b):
 p=d/(name+'.tex');s=p.read_text();assert s.count(a)==1,a;p.write_text(s.replace(a,b))
for name in ['front','supplementary']:
 change(name,'Model Audits: Certified',r'Model Audits:\\Certified')
abstract=r"""A model registry can certify several comparisons and still leave the decision to replace an incumbent unresolved. Which labels should it buy or verify? We study paired differences in area under the receiver operating characteristic curve (AUROC) under a shared budget. On completed archives, alternating feasible purchases with proofs of incompatibility narrowed the total gap between feasible and upper counts by 32.0\% across 3,888 cases. This identified 974 additional minimum budgets on a fixed grid. Before acquisition, a switching rule preserves the certified count of a purchase-first policy when reviews confirm labels. It improved 31 of 468 simulated cases and tied the rest. When one review can change a label and one error can remain outside the batch, a weighted graph gives the exact cost of protecting specified decisions. Separate worst-case charges for review and loss can nearly double their joint cost. Yet in a held-back replay of human judgments the graph ruled out time savings in 102 of 106 blocks before review. This distinction helps a registry decide when sequential review warrants the extra coordination."""
print('words',len(abstract.split()));assert len(abstract.split())<200
change('front',re.search(r'\\begin{abstract}\n(.*?)\n\\end{abstract}',(d/'front.tex').read_text())[1],abstract)
change('main','A model registry must decide',r"""An audit team has four compulsory checks. It can schedule every follow-up now or wait to see which answer changes. When could waiting save even one review? In our final replay of human judgments, the team could rule out any saving in 102 of 106 blocks using the archive alone. Identifying the remaining four is a practical reason to study the structure of a certificate.

A model registry must decide""")
s=(d/'main.tex').read_text()
idx=s.index(r'\chart{.90}{risk}')
end=s.index('\n',idx)
change('main',s[idx:end],s[idx:end]+'\n'+Path('review/case31.tex').read_text())
change('main',r'\input{external14}',r'\FloatBarrier\input{external14}')
change('main','A prospective evaluation should',r'Use the archived graph to screen out batches with no possible saving before arranging sequential work. The response-time study found savings in only two to three blocks per 106. A prospective evaluation should')
change('position','Labeling only disagreements can leave shared outcomes unresolved.',r"""Four recent preprints delimit the contribution. Bui \& Mai (2026) price reviews and answer keys to select a procedure by its number of correct answers. Kuboyama (2026) gives a prelabel bound and a covering relaxation for identifying a selective predictor by area under the generalized risk--coverage curve. Both distinguish what a completed record can prove from what an auditor can discover. Our certificate must accommodate label corrections and multiple fixed AUROC directions. Fern\'andez-Barrios et al. (2026) bound F1 rankings after disagreement labels are known. Weng et al. (2026) study parallel requests in a supplied order for exact binary model comparisons. Our time study charges summed human effort for a set determined by a changed reply. Its queue calculation uses standard predictive calibration ideas (Lei et al., 2018; Vovk, 2012).

Labeling only disagreements can leave shared outcomes unresolved.""")
def ref(n,anchor,line):
 tag=r'\par\noindent\hangindent=1.5em '
 prefix=tag+anchor if anchor else r'\endgroup'
 if anchor:change(n,prefix,tag+line+r'\par\vspace{1pt}'+'\n'+prefix)
 else:
    p=d/(n+'.tex');s=p.read_text();i=s.rindex(prefix);p.write_text(s[:i]+tag+line+r'\par\vspace{1pt}'+'\n'+s[i:])
for n in ['apa-refs','supplementary']:
 ref(n,'Liu,' if n=='apa-refs' else 'Northcutt,',r"Lei, J., G'Sell, M., Rinaldo, A., Tibshirani, R. J., \& Wasserman, L. (2018). Distribution-free predictive inference for regression. \emph{Journal of the American Statistical Association, 113}(523), 1094--1111. \url{https://doi.org/10.1080/01621459.2017.1307116}")
 ref(n,'',r'Vovk, V. (2012). Conditional validity of inductive conformal predictors. \emph{Proceedings of Machine Learning Research, 25}, 475--490. \url{https://proceedings.mlr.press/v25/vovk12.html}')
for anchor,line,id in [
 ('Chlam',r'Bui, T. V., \& Mai, T. (2026). \emph{Who should verify? Reviewer selection with partial information and outcome audits}', '2611.26770'),
 ('Fisher,',r"Fern\'andez-Barrios, R., Pastor-L\'opez, I., Gonz\'alez-Santocildes, A., \& Garc\'ia Bringas, P. (2026). \emph{When disagreement labels do not identify F1 rankings}",'2611.01712'),
 ('La Malfa,',r'Kuboyama, T. (2026). \emph{How many labels does model choice need? Certificates and budgets for selective prediction}', '2609.18622'),
 ('',r'Weng, H., Chen, Z., Yang, Q., Yu, Q., Zhou, Y., Mo, Z., Wang, X., Wu, C., Xia, J., Pan, H., \& Fu, H. (2026). \emph{When can randomization and time forecasts help exact model comparison?}', '2612.28508')]:
 ref('apa-refs',anchor,line+r' [Preprint]. arXiv. \url{https://arxiv.org/abs/'+id+'}')
x=pd.read_csv('results/E549/time.csv');q=max(x.ratio[:50]);u=x.iloc[50:]
a=(u.fixedPred*q-u.fixedTime).median();b=(u.adaptivePred*q-u.worstTime).median()
print('first',q,sum(u.ratio<=q),a,b)
sup=Path('review/supp31.tex').read_text().replace(r'\firstfactor',f'{q:.3f}').replace(r'\firstcovered',str(sum(u.ratio<=q))).replace(r'\firstspare',f'{a/1000:.2f}/{b/1000:.2f}')
change('supplementary',r'\medskip\entry{}{References}',r'\entry{S24}{Human review time and queue budgets}{guide24}'+'\n'+r'\medskip\entry{}{References}')
change('supplementary',r'\section*{References}',sup+'\n'+r'\FloatBarrier\section*{References}')
(d/'highlights.txt').write_text("""A shared budget funds both missing labels and checks of existing labels.
The search identifies 974 more minimum budgets on a grid of 6,480 targets.
A graph identifies when waiting for a reply can save review work.
Separate worst-case fees and losses can nearly double their joint charge.
The graph ruled out time savings in 102 of 106 blocks in the final replay.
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
    assert len(links)==28 and all('S%d.'%i in doc[l['page']].get_text() for i,l in enumerate(links[:24],1))
    assert 'References' in doc[links[24]['page']].get_text()
assert not errors
print('PASS main and supplement, linked S24 and 4 directly competing preprints')
