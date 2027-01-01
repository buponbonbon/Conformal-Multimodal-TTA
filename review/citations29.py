# RUN 539b Allow long proceedings URLs to wrap and validate both reference lists.
# RUN 539 Reconcile both bibliographies, replace preprint links and test both anonymous PDFs.
import re,sys,tempfile,zipfile,subprocess as sp,shutil,fitz
from pathlib import Path
o=Path('results/E'+sys.argv[1])
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
with zipfile.ZipFile('results/E538c/source.zip') as z:z.extractall(d)
def read(n):return (d/(n+'.tex')).read_text()
def write(n,s):(d/(n+'.tex')).write_text(s)
refs={}
for line in read('apa-refs').splitlines():
 if '1.5em ' not in line:continue
 raw=line.split('1.5em ')[1].split(r'\par\vspace')[0]
 name=raw.split(',')[0]
 year=re.search(r'\((\d{4})\)',raw)[1]
 refs[name+year]=raw
assert len(refs)==48
def update(k,venue,url):
 text=refs[k].split(r'\url{')[0].replace('arXiv. ','').replace(r'\emph{arXiv}. ','').strip()
 refs[k]=text+(' '+venue if venue else '')+(r' \url{'+url+'}' if url else '')
update('Ash2020','','https://openreview.net/forum?id=ryghZJBKPS')
update('Sener2018','','https://openreview.net/forum?id=H1aIuk-RW')
update('Golovin2011','','')
update('Golovin2010','','https://proceedings.neurips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html')
update('Grinsztajn2022','','https://proceedings.neurips.cc/paper_files/paper/2022/hash/0378c7692da36807bdec87ab043cdadc-Abstract-Datasets_and_Benchmarks.html')
update('Gupta2011','IEEE Symposium on Foundations of Computer Science (pp. 827--836).','https://doi.org/10.1109/FOCS.2011.48')
update('Northcutt2021','NeurIPS Datasets and Benchmarks, 1.','https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/f2217062e9a397a1dca429e7d70bc6ca-Abstract-round1.html')
update('Papadopoulos2016',r'\emph{IEEE Conference on Computer Vision and Pattern Recognition}.','https://www.cv-foundation.org/openaccess/content_cvpr_2016/html/Papadopoulos_We_Dont_Need_CVPR_2016_paper.html')
update('Peterson2019','','https://doi.org/10.1109/ICCV.2019.00971')
held='Chow2015 Duan2026 Fernández-Barrios2026 Kuboyama2026 Li2026 Houlsby2011 Goh2023'.split()
(o/'prior-work.txt').write_text('\n\n'.join(refs.pop(k) for k in held))
del refs['Quinlan1986']
refs.update(dict(
 Gal2017=r'Gal, Y., Islam, R., \& Ghahramani, Z. (2017). Deep Bayesian active learning with image data. \emph{Proceedings of Machine Learning Research, 70}, 1183--1192. \url{https://proceedings.mlr.press/v70/gal17a.html}',
 Begg1983=r'Begg, C. B., \& Greenes, R. A. (1983). Assessment of diagnostic tests when disease verification is subject to selection bias. \emph{Biometrics, 39}(1), 207--215. \url{https://doi.org/10.2307/2530820}',
 Efron1979=r'Efron, B. (1979). Bootstrap methods: Another look at the jackknife. \emph{The Annals of Statistics, 7}(1), 1--26. \url{https://doi.org/10.1214/aos/1176344552}',
 Dixon1946=r'Dixon, W. J., \& Mood, A. M. (1946). The statistical sign test. \emph{Journal of the American Statistical Association, 41}(236), 557--566. \url{https://doi.org/10.1080/01621459.1946.10501898}',
 Pedregosa2011=r'Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., \& Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. \emph{Journal of Machine Learning Research, 12}, 2825--2830. \url{https://jmlr.org/papers/v12/pedregosa11a.html}',
 Cleanlab=r'Cleanlab. (n.d.). \emph{Multiannotator scoring and active learning} [Software documentation]. \url{https://docs.cleanlab.ai/stable/cleanlab/multiannotator.html}',
 Google=r'Google. (n.d.). \emph{CP-SAT solver} [OR-Tools documentation]. \url{https://developers.google.com/optimization/cp/cp_solver}',
 HiGHS=r'HiGHS. (n.d.). \emph{High-performance parallel linear optimization software}. \url{https://highs.dev/}'))
for n in ["front","supplementary"]:write(n,read(n).replace("xcolor,url,placeins","xcolor,xurl,placeins"))
for n in ['main','appendix','policies17','position','supplementary']:
 s=read(n).replace('Houlsby et al., 2011','Gal et al., 2017').replace(r'Goh \& Mueller, 2023','Cleanlab, n.d.').replace(r'Goh \& Mueller (2023)','Cleanlab (n.d.)')
 if n=='main':
    s=re.sub(r'Kuboyama bounds .*?2026\)\. ','',s)
    s=re.sub(r'ReHedge studies .*?2026\)\. ','',s)
    s=s.replace('DriftGuard studies','Moussa (2026) studies').replace('shift (Moussa, 2026).','shift.')
    s=s.replace('18 previously studied sources','18 sources from the INRIA benchmark (Grinsztajn et al., 2022)').replace('; Quinlan, 1986','')
    s=s.replace('We resampled sources','We used the bootstrap (Efron, 1979) and resampled sources').replace('adds source deletion and sign tests.',r'adds source deletion and sign tests (Dixon \& Mood, 1946).')
    s=s.replace('Goyal (2026, Theorems','The Zenodo research package by Goyal (2026, Theorems')
    s=s.replace('committee disagreement (Gal','a committee adaptation of Bayesian disagreement (Gal')
 if n=='position':
    s=s.replace('Robust policy optimization can protect baseline return under model uncertainty (Chow et al., 2015).','')
    s=re.sub(r'Fernández-Barrios et al.*?The algebra differs\.', 'Labeling only disagreements can leave shared outcomes unresolved. We make no priority claim for this observation.',s)
    s=re.sub(r'Li \(2026\) bounds.*?Our ceiling instead',r'Selective verification can bias diagnostic accuracy estimates (Begg \\& Greenes, 1983). Our analysis does not estimate accuracy for a target population. The ceiling',s)
    s=re.sub(r'^(Li|Kuboyama|Fernández-Barrios) .*? & .*\n','',s,flags=re.M)
 if n=='appendix':
    s=s.replace('we fitted 32-tree ensembles','we fitted 32-tree random forests and extremely randomized trees (Breiman, 2001; Geurts et al., 2006)').replace('The sign test drops',r'The sign test (Dixon \& Mood, 1946) drops').replace('paired bootstrap retains','paired bootstrap (Efron, 1979) retains')
 if n=='supplementary':
    s=s.replace('scikit-learn datasets','scikit-learn datasets (Pedregosa et al., 2011)').replace('PMLB inventory','PMLB inventory (Olson et al., 2017)').replace('Use all flagged rows in the five named collections','Use all flagged rows in the five collections of Northcutt et al. (2021)').replace('HiGHS mixed-integer optimization and OR-Tools CP-SAT','HiGHS mixed-integer optimization (HiGHS, n.d.) and OR-Tools CP-SAT (Google, n.d.)').replace('uses the BALD expression','adapts the BALD expression used in Bayesian active learning')
    s=s.split(r'\section*{References}')[0]
 write(n,s)
def bib(keys):
 return '\\begingroup\\small\\raggedright\\sloppy\n'+''.join(r'\par\noindent\hangindent=1.5em '+refs[k]+r'\par\vspace{1pt}'+'\n' for k in sorted(keys,key=lambda k:k.lower()))+'\\endgroup\n'
for n in ['main','supplementary']:
 body=re.sub(r'\\input\{([^}]+)\}',lambda m:read(m[1]) if m[1]!='apa-refs' else '',read(n))
 keys=[]
 for k,v in refs.items():
    author=v.split(',')[0].split('. (')[0]
    year=re.search(r'\((\d{4}|n.d.)\)',v)[1]
    if re.search(r'(?<!\w)'+re.escape(author)+r'(?!\w)[^;\n]{0,36}?'+re.escape(year),body):keys.append(k)
 print(n,len(keys),'absent',set(refs)-set(keys))
 if n=='main':
    write('apa-refs','\\section*{References}\n'+bib(keys))
 else:
    write(n,read(n)+'\\section*{References}\\phantomsection\\label{guideref}\n\\addcontentsline{toc}{section}{References}\n'+bib(keys)+'\\end{document}\n')
 (o/(n+'.txt')).write_text('\n'.join(sorted(keys))+'\n')
with zipfile.ZipFile(o/'source.zip','w',8) as z:
 for p in d.iterdir():z.write(p,p.name)
for n in ['main','supplementary']:
 r=sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=d,capture_output=True)
 log=(d/(n+'.log')).read_text()
 for l in log.splitlines():
    if 'Overfull' in l or 'undefined references' in l:print(l)
 if r.returncode:raise ValueError(log[-900:])
 shutil.copy(d/(n+'.pdf'),o)
 doc=fitz.open(o/(n+'.pdf'))
 text=' '.join(p.get_text() for p in doc)
 print(n,len(doc))
 assert not re.search('arxiv|preprint|\\?\\?',text,re.I) and 'Overfull' not in log
 if n=='main':assert len(doc)<=25
 else:
    links=doc[0].get_links()
    assert len(links)==25 and all('S%d.'%i in doc[l['page']].get_text() for i,l in enumerate(links[:21],1))
    assert 'References' in doc[links[21]['page']].get_text()
with zipfile.ZipFile('results/E538c/Review.zip') as old,zipfile.ZipFile(o/'Review.zip','w',8) as z:
 for f in old.namelist():z.writestr(f,(o/f).read_bytes() if f in ['source.zip','main.pdf','supplementary.pdf'] else old.read(f))
print('PASS both PDFs, no arXiv, linked guide')
