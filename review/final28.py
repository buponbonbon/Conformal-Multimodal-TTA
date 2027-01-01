# RUN 532 Balanced two-class separation theorem and supplementary checks.
from pathlib import Path
import re,zipfile,tempfile,subprocess,sys,fitz
o=Path('results/E'+sys.argv[1])
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    with zipfile.ZipFile('results/E529/source.zip') as z:z.extractall(d)
    def replace(name,key,new):
        p=d/(name+'.tex')
        s=p.read_text()
        assert s.count(key)==1,key
        p.write_text(s.replace(key,new))
    p=d/'front.tex'
    replace('front','In strict rankings this can reduce','With balanced classes and strict rankings this can reduce')
    print('words',len(p.read_text().splitlines()[21].split()))
    replace('main','This separation concerns preserving specified decisions',r'''\begin{corollary}
The same $n$ versus two separation holds for arbitrarily large balanced archives with both classes represented after every allowed change.
\end{corollary}
\begin{proof}
Take $h$ positives and $h$ negatives, with $h$ a positive multiple of 100. Realize any desired edge joining a negative and a positive by a separate pair of rankings. In ascending order the second ranking places the negative endpoint first, then the other $h-1$ positives, then the other $h-1$ negatives, then the positive endpoint. For the first ranking interchange the endpoints and move the first $s=h/100-1$ interior negatives before the interior positives, preserving order within each moved block.

The endpoint contrasts are $4h-2$ and $-(4h-2)$. Interior positives have contrast $2s$, moved negatives have contrast $-2(h-1)$ and other entries have zero contrast. The initial deficit in rank-sum units is
\[
 h^2/50-d^\top y=6h+h/50-4.
\]
Flipping an endpoint adds $4h-2$ to the sum. No other flip increases it. With at most two changes the threshold $p(2h-p)/50$ drops by at most $4/50$. Thus even one endpoint together with an interior change cannot pass. Flipping both endpoints passes since $8h-4$ exceeds the deficit. Exactly the requested edge is realized and each direction is initially stable. Repeating this construction for successive edges of an alternating path on all $2h$ vertices gives a connected graph. Requiring one end of the path forces a full fixed batch, whereas its closed neighborhood costs two unit reviews.
\end{proof}

This separation concerns preserving specified decisions''')
    replace('supplementary',r'\end{document}',r'''\paragraph{Balanced construction.}
For $h=100,200,300,400,500,1000$ use one representative opposite-class edge at each size. Relabeling within classes realizes any other such edge. For each pair of permutations enumerate all zero-, one- and two-flip masks using integer rank sums. All 3,102,506 masks matched the edge predicate. In addition compare rank sums with explicit favorable positive--negative pairs on seven masks per size. The 42 comparisons agreed. The largest example has 2,000 rows and at least 998 members of each class after any two changes. These are deliberately constructed rankings, not measurements of prevalence or typical savings.
\end{document}''')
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
