# RUN 406 Compile integrated manuscript from Git and check new totals and references.
import subprocess as sp,shutil,sys,tempfile
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
out=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    snap=sp.check_output(['git','archive','HEAD','v10/paper','v8/paper/related.bib','v7/paper/actions.bib','v6/paper/references.bib','eswa-paper/layout.tex','results/E377','results/E384','results/E389/forest.pdf','results/E392b','results/E395'])
    sp.run(['tar','xf','-'],cwd=d,input=snap,check=True)
    for f in (d/'v10/paper').glob('*.tex'):shutil.copy(f,d)
    for f in ['v8/paper/related.bib','v7/paper/actions.bib','v6/paper/references.bib','eswa-paper/layout.tex','results/E377/graphical-abstract.pdf','results/E389/forest.pdf','v10/paper/main.tex','v10/paper/extra.bib']:shutil.copy(d/f,d)
    assert all(len(x)<=85 for x in (d/'v10/paper/highlights.txt').read_text().splitlines())
    x=pd.read_csv(d/'results/E392b/bounds.csv').query('budget>0')
    z=x.assign(base=x.upper==x.value,final=x.upper9==x.lower9).groupby('budget')[['base','final']].sum()
    assert z.final.tolist()==[489,143,65,242,516,634] and z.base.sum()==1800
    a=pd.read_csv(d/'results/E395/paired.csv')
    assert sum((a.e>a.r)&(a.low>0))==18
    assert sum((a.e>a.r)&(a.arm=='vote')&(a.low>0))==3 and not (a[a.arm=='first'].low>0).any()
    ax=z.rename(columns={'base':'Split bound with blind plans','final':'Reserve bound with offline search'}).plot.bar(color=['#92b7b0','#0c605d'],figsize=(8,3.2),rot=0,width=.78)
    ax.set(xlabel='Additional budget',ylabel='Certified optima',ylim=(0,730))
    ax.bar_label(ax.containers[1],padding=3)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,1.22),ncol=2,frameon=False)
    ax.spines[['top','right']].set_visible(False)
    plt.tight_layout();plt.savefig(d/'closure.pdf')
    g=pd.read_csv(d/'results/E384/by_source.csv').groupby(['e','r']).mean(numeric_only=True)
    rows=[f'{e} & {r} & '+' & '.join(f'{row[k]:.3f}' for k in ['adaptive','buy','first','static','envelope'])+chr(92)*2 for (e,r),row in g.iterrows()]
    src=d/'main.tex'
    src.write_text(src.read_text().replace(chr(92)+'input{rows}',chr(10).join(rows)))
    p=sp.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=d,stdout=sp.PIPE,stderr=sp.STDOUT)
    if p.returncode:raise RuntimeError(p.stdout.decode(errors='replace')[-3500:])
    log=(d/'main.log').read_text()
    assert not any(t in log for t in ['undefined citations','undefined references','Overfull']),[x for x in log.splitlines() if 'Overfull' in x or 'undefined' in x]
    bib=(d/'main.bbl').read_text()
    for key in ['committee9','entropy9','kub','goyal','noise','noisy24','poss','stoch','clean7','activelab7','lamalfa6','satohUno2006','kossen21a']:assert '{'+key+'}' in bib,key
    for f in ['main.pdf','closure.pdf']:shutil.copy(d/f,out)
    import zipfile
    with zipfile.ZipFile(out/'source.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
        for f in d.iterdir():
            if f.is_file() and f.suffix in ('.tex','.bib','.pdf') and f.name!='main.pdf':archive.write(f,f.name)
        archive.write(d/'v10/paper/highlights.txt','highlights.txt')
    print('PASS clean paper build',bib.count(chr(92)+'bibitem'),'references, checked primary totals')
