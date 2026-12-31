# RUN 507 Final editorial and proof pass. Verify source, required fields and PDFs.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E502/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    old='Buying or verifying labels for robust AUROC comparisons under a shared budget'
    title='When to buy or verify labels for robust AUROC comparisons under a shared budget'
    for name in ['front','supplementary']:replace(name,old,title)
    replace('front',Path('review/abstract23.txt').read_text().strip(),Path('review/abstract24.txt').read_text().strip())
    (d/'highlights.txt').write_text(Path('review/highlights24.txt').read_text())
    for p in list(d.glob('*.bib'))+list(d.glob('*.bst')):p.unlink()
    replace('questions','Our main acquisition policy,', 'The first decision is which guarantee to fund. We derive the exact cost of matching every affordable policy and show that its ratio to the original budget can grow without bound. For a single reference, our main acquisition policy,')
    replace('main','We ask for one policy covering all these targets.',r'''We ask for one policy covering all these targets. The distinction is in the benchmark. A certificate for a Boolean function fixes its value on a given input. Here the auditor must certify a count across several comparisons and can choose different comparisons on different paths. The budget is fixed across archives, but the required count can vary. The decision tree recursion and the threshold search argument below are standard techniques. We use them to characterize the audit cost and to exhibit the threshold within a paired AUROC problem.''')
    replace('main',r'Matching all policies feasible at $B$ within $t$ decisions is possible at budget $b$ exactly when $b\ge K_t(B)$.',r'For every $B$ and $t$, the following recursion computes the least budget needed to match all policies that spend at most $B$ on every path, allowing a shortfall of $t$ decisions.')
    replace('main',r'Answer the first $k-2$ purchases',r'Suppose a policy spends strictly less than $k$ on every path. It cannot review any record. Answer the first $k-2$ purchases')
    replace('main',r'Any successful policy must therefore spend at least $k$.',r'Stopping at any such prefix would fail on a compatible archive. Hence every successful policy must spend at least $k$ on some path.')
    replace('main','For a target of one, that allowance removes the requirement entirely.',r'For a target of one, that allowance removes the requirement entirely. Restricting attention to the 298 cases where at least one archive had a target of two or more, the number requiring extra funds fell from 178 to eight. This is a descriptive sensitivity check on the same panels.')
    replace('supplementary','E501c checked',r'E506 additionally enumerated every deterministic purchase tree up to stopping for the threshold construction at $k=2,3,4$ (9, 244 and 238,145 trees respectively). No review can fit below the claimed cost. For each archive we took the maximum count over all trees costing at most two and then minimized worst-path cost over trees attaining those maxima simultaneously. The resulting costs were two, three and four. E501c checked')
    replace('main','Source tables, processing choices and the release inventory are specified in the supplementary material. Derived aggregate tables and a synthetic example accompany the manuscript. Restricted outcomes and sensitive row-level information are excluded.',r'The supplementary material describes the source datasets, selection rules and processing steps. The accompanying evidence archive contains derived counts, synthetic examples and code for the simultaneous-budget calculation. It excludes individual records from the original datasets. Source data remain subject to their respective access and licensing terms.')
    replace('main',r'Golovin et al., 2013; Golovin \& Krause, 2017',r'Golovin \& Krause, 2011; Golovin et al., 2010')
    p=d/'apa-refs.tex'
    refs=p.read_text().splitlines()
    for j,s in enumerate(refs):
        if 'hangindent' not in s:continue
        if 'Bernhardt,' in s:
            s=s.replace('Bernhardt, M. et al.',r'Bernhardt, M., Castro, D. C., Tanno, R., Schwaighofer, A., Tezcan, K. C., Monteiro, M., Bannur, S., Lungren, M. P., Nori, A., Glocker, B., Alvarez-Valle, J., \& Oktay, O.').replace('Nature Communications}.','Nature Communications, 13}, Article 1161.')
        if 'Geurts,' in s:s=s.replace('Machine Learning}.','Machine Learning, 63}(1), 3--42.')
        if 'Breiman,' in s:s=s.replace('Machine Learning}.','Machine Learning, 45}(1), 5--32.')
        s=s.replace('Approximation and Online Algorithms}.','Approximation and Online Algorithms} (pp. 190--210).').replace('Workshop on Computational Learning Theory}.','Workshop on Computational Learning Theory} (pp. 287--294).')
        for key,link in [('Goh, H.', '2301.11856'),('Adaptive submodularity:', '1003.3967'),('Near-optimal bayesian','1010.3091'),('Grinsztajn,','2207.08815')]:
            if key in s:
                s=s.replace(r'\par\smallskip',r' \url{https://arxiv.org/abs/'+link+r'}\par\smallskip')
                s=s.replace('(2017)','(2011)').replace('(2013)','(2010)').replace('bayesian','Bayesian').replace('stochastic optimization}.','stochastic optimization}. Journal of Artificial Intelligence Research, 42, 427--486.').replace('noisy observations}.','noisy observations}. Advances in Neural Information Processing Systems, 23.')
        refs[j]=s
    p.write_text('\n'.join(refs)+'\n')
    assert sum('url{' in s for s in refs)==41
    print('abstract',len(Path('review/abstract24.txt').read_text().split()))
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
