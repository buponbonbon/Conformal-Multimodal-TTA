# RUN 417 Verify standalone V11 source and package analysis inputs, scripts and results.
import hashlib, pathlib, subprocess, tempfile, sys, zipfile
P=pathlib.Path
base=P('results/E416b')
def extract(p):
    return subprocess.check_output(['pdftotext',str(p),'-'])
with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile(base/'source.zip') as z:
        z.extractall(d)
    for stem in ['main','preview']:
        subprocess.run(['latexmk','-pdf','-interaction=nonstopmode','-halt-on-error',stem+'.tex'],cwd=d,check=True,stdout=subprocess.DEVNULL)
        assert extract(P(d)/(stem+'.pdf'))==extract(base/(stem+'.pdf'))
out=P('results/E'+sys.argv[1])/'review.zip'
files=[base/n for n in ['source.zip','main.pdf','preview.pdf']]+[P('review/REVIEW.md'),P('review/paper/highlights.txt')]
for pat in 'E409b/*.pdf E389/forest.pdf E377/graphical-abstract.pdf E408/*.csv E411/sources.json E398/sources.csv E384/paired.csv E395/paired.csv E386/trees.json E392b/bounds.csv E244/fit.txt'.split()+[f'E{i}/*.csv' for i in range(399,406)]:
    files.extend(P('results').glob(pat))
if P('v9/example.json').exists():
    files.append(P('v9/example.json'))
files.extend(P(p) for p in ['review/V11.md','review/inverse.py','review/paired11.py','review/check11.py','results/E383/blind.csv','results/E391b/blind.csv'])
for pat in ['E414/*.csv','E415/*.csv']: files.extend(P('results').glob(pat))
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in files:
        z.write(p)
    z.writestr('SHA256SUMS',''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p}\n' for p in files))
with zipfile.ZipFile(out) as z:
    for line in z.read('SHA256SUMS').decode().splitlines():
        h,name=line.split('  ')
        assert hashlib.sha256(z.read(name)).hexdigest()==h
print('Standalone rebuild matched text of both PDFs, verified',len(files),'files by SHA256')
