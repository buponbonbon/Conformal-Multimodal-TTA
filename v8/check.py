# RUN 389 Complete replay after typesetting repair. Invert unseen bits at every decision batch on the replay panel.
# RUN 387b Resume PDF after successful numerical and browser replay. Inline table before compiling and retain full TeX diagnosis.
# RUN 387 Clean export replay, V7 regression and supplement. Require identical tables, seven references and no overflow.
import tempfile,sys,subprocess as sp,shutil
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
out=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    resume=sys.argv[1]=='387b'
    extra=['results/E384','results/E386b'] if resume else []
    snap=sp.check_output(['git','archive','HEAD','v8','v7','v6/paper','v3','budgetlab','eswa-paper/layout.tex','results/E244','results/E245','results/E368','results/E383','results/E386',*extra])
    sp.run(['tar','xf','-'],cwd=d,input=snap,check=True)
    def run(args):
        sp.run(['python',*args],cwd=d,check=True)
    if not resume:
        for i,script,files in [('382','exact',['exact.csv']),('384','stats8',['by_source.csv','paired.csv','means.csv']),('386b','upper',['bounds.csv'])]:
            folder=Path('results/E'+i)
            (d/folder).mkdir()
            run(['v8/'+script+'.py',i])
            for f in files:assert (folder/f).read_bytes()==(d/folder/f).read_bytes()
        source=d/'v8/blind.py'
        assert source.read_text().count('if not order:')==1
        source.write_text(source.read_text().replace('if not order:', 'if True:'))
        run(['-c',"""import sys
sys.path.insert(0,'v8')
import blind as b,pandas as pd
b.scan=b.compile_scan()
name,_,y,d,_=next(b.panels(10))
df=pd.read_csv('results/E383/blind.csv')
rows=[row for seed in (383,384,385) for row in b.worker((name,d,y,seed))]
pd.testing.assert_frame_equal(df[df.panel==name].reset_index(drop=True),pd.DataFrame(rows,columns=df.columns))
print('one panel matched',len(rows))"""])
        run(['v7/history.py'])
    for path in ['eswa-paper/layout.tex','v6/paper/references.bib','v7/paper/actions.bib','v8/paper/related.bib','v8/paper/main.tex']:
        shutil.copy(d/path,d)
    g=pd.read_csv(d/'results/E384/by_source.csv').groupby(['e','r']).mean(numeric_only=True)
    with (d/'rows.tex').open('w') as f:
        for (e,r),row in g.iterrows():
            f.write(f'{e} & {r} & '+' & '.join(f'{row[k]:.3f}' for k in ['adaptive','buy','first','static','envelope'])+chr(92)*2+'\n')
    a=pd.read_csv(d/'results/E384/paired.csv')
    assert sum((a.comparator!='envelope')&(a.low>0))==35
    assert sum(pd.read_csv(d/'results/E386b/bounds.csv').eval('value==upper'))==2448
    fig,ax=plt.subplots(figsize=(8,2.15))
    for i,t in enumerate(a[a.comparator=='first'].itertuples()):
        ax.plot([t.low,t.high],[i,i],color='#0c7068',lw=2)
        ax.scatter(t.delta,i,s=36,color='#0c7068' if t.low>0 else '#b64c16',zorder=5)
    ax.set_yticks(range(6),[f'e = {e}    r = {r}' for e in [1,5,10] for r in [0,1]])
    ax.invert_yaxis();ax.axvline(0,color='#33444a',lw=1)
    for spine in ax.spines.values():spine.set_visible(False)
    ax.grid(axis='x',alpha=.2);fig.tight_layout()
    fig.savefig(d/'forest.pdf')
    src=d/'main.tex'
    src.write_text(src.read_text().replace(chr(92)+'input{rows}',(d/'rows.tex').read_text()))
    p=sp.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=d,stdout=sp.PIPE,stderr=sp.STDOUT)
    if p.returncode:raise RuntimeError(p.stdout.decode(errors='replace')[-4000:])
    log=(d/'main.log').read_text()
    assert 'undefined citations' not in log and 'undefined references' not in log
    assert (d/'main.bbl').read_text().count('\\bibitem')==7
    assert 'Overfull' not in log,[x for x in log.splitlines() if 'Overfull' in x]
    for f in ['main.pdf','forest.pdf']:shutil.copy(d/f,out)
    if resume:print('PASS seven references, source tables and typesetting')
    else:print('PASS Git export, E382/E384/E386b tables, one panel, V7 regression, seven references')
