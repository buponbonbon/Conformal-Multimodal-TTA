# RUN 493 Final V22 ESWA manuscript with matched order controls.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E488/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    replace('main','S1--S12','S1--S13')
    replace('main',r'\paragraph{Which decisions must survive?}',r'''\paragraph{Does the purchase order explain the advantage?}
On the 37 PMLB tasks we also gave four external acquisition strategies the same terminal review search and the same option to switch early. The strategies use committee disagreement (Houlsby et al., 2011), core-set distances (Sener \& Savarese, 2018), surrogate gradients (Ash et al., 2020) and entropy sampling inspired by active testing (Kossen et al., 2021). These are adaptations to frozen model outputs. They compare acquisition orders, not end-to-end model training.

Across 444 cases, original B+ certified 880 decisions. The strongest external order by total was price-adjusted committee disagreement with switching (801). B+ won 93 cases, tied 313 and lost 38 against that order, with a maximum loss of three decisions. The original enhanced purchase-first reference remained closer at 854. Adding the switch to each external order gained 5 to 15 decisions in aggregate at the primary seed, with no losses relative to that same order. Thus the safeguard transfers across the tested orders, but it cannot protect against a better choice of purchase by another policy (Supplementary Section~S13).

\paragraph{Which decisions must survive?}''')
    replace('supplementary',r'\end{document}',Path('review/extra22.tex').read_text()+r'\end{document}')
    prefix=r'\par\noindent\hangindent=1.5em '
    replace('apa-refs',prefix+'Bernhardt',prefix+r'Ash, J. T., Zhang, C., Krishnamurthy, A., Langford, J., \& Agarwal, A. (2020). Deep batch active learning by diverse, uncertain gradient lower bounds. \emph{International Conference on Learning Representations}. \url{https://arxiv.org/abs/1906.03671}\par\smallskip'+'\n'+prefix+'Bernhardt')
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
