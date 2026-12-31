import re, subprocess
from pathlib import Path
def format_apa(d):
    files=list(d.glob('*.tex'))
    pat=r'\\cite([pt])\{([^}]+)\}'
    groups=sorted(set(m for f in files for m in re.findall(pat,f.read_text())))
    md=[]
    for mode,keys in groups:
        names=['@'+k for k in keys.split(',')]
        md.append('['+'; '.join(names)+']' if mode=='p' else ' and '.join(names))
    rendered=subprocess.check_output(['pandoc','--citeproc','--fail-if-warnings','--wrap=none','--csl=review/apa.csl','-t','latex']+['--bibliography='+str(f) for f in sorted(d.glob('*.bib'))],input='\n\n'.join(md),text=True)
    body,refs=rendered.split(r'\phantomsection\label{refs}')
    mapping=dict(zip(groups,body.strip().split('\n\n'),strict=True))
    for f in files:
        f.write_text(re.sub(pat,lambda m:mapping[m.groups()],f.read_text()))
    entries=re.split(r'\\bibitem\[\\citeproctext\]\{ref-[^}]+\}',refs.split(r'\end{CSLReferences}')[0])[1:]
    assert len(entries)==35
    (d/'apa-refs.tex').write_text('\\section*{References}\n\\begingroup\\small\\raggedright\\sloppy\n'+''.join('\\par\\noindent\\hangindent=1.5em '+e.strip()+'\\par\\smallskip\n' for e in entries)+'\\endgroup\n')
