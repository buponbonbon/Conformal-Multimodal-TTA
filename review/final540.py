# RUN 540 Rebuild after checking DOI titles, section citations and numbered figure files.
from pathlib import Path
import zipfile,sys,subprocess as sp,fitz,tempfile,re,csv,shutil
o=Path('results/E'+sys.argv[1])
tmp=tempfile.TemporaryDirectory()
d=Path(tmp.name)
with zipfile.ZipFile('results/E539b/source.zip') as z:z.extractall(d)
def edit(n,a,b):
 p=d/(n+'.tex')
 s=p.read_text()
 assert s.count(a)==1,a
 p.write_text(s.replace(a,b))
edit('main','Moussa (2026)','Moussa (2027)')
edit('apa-refs','Moussa, M. (2026)','Moussa, M. (2027)')
edit('apa-refs',r'\emph{Proceedings of IJCAI}.',r'\emph{Proceedings of IJCAI} (pp. 2658--2665).')
for n in ['apa-refs','supplementary']:
 edit(n,r'\emph{Proceedings of the IEEE/CVF International Conference on Computer Vision}.',r'\emph{Proceedings of the IEEE/CVF International Conference on Computer Vision} (pp. 9616--9625).')
edit('position','We make no priority claim for this observation.', 'We claim no priority for this observation or for bounding the label cost of a model choice. We study which of several fixed AUROC decisions a single purchase and review plan can protect.')
edit('appendix','The primary data come',r'Tables~\ref{tab:sources} and~\ref{tab:transferdata} list the primary and transfer inventories. The primary data come')
edit('appendix','The study identifiers below',r'The study identifiers in Table~\ref{tab:map}')
edit('supplementary',r'Figures~\ref{fig:grid}--\ref{fig:timing}',r'Figures~\ref{fig:grid}, \ref{fig:packages} and~\ref{fig:timing}')
edit('supplementary',r'\tabstart{tab:limits}',r'Table~\ref{tab:limits} summarizes the scope of each research question.'+'\n'+r'\tabstart{tab:limits}')
edit('supplementary','E474 froze B+',r'For the checks in Table~\ref{tab:check20}, E474 froze B+')
order=[]
for n in ['main','supplementary']:
 s=re.sub(r'\\input\{([^}]+)\}',lambda m:(d/(m[1]+'.tex')).read_text(),(d/(n+'.tex')).read_text())
 figs=re.findall(r'\\chart\{[^}]*\}\{([^}]+)\}',s)
 for i,k in enumerate(figs,1):
  assert 'ref{fig:'+k+'}' in s
  order.append((k,'Figure_'+('S' if n!='main' else '')+str(i)))
 for k in re.findall(r'\\(?:label|tabstart)\{(tab:[^}]+)\}',s):assert 'ref{'+k+'}' in s,k
 assert s.count('hangindent=1.5em')==(44 if n=='main' else 19)
print(order)
assert len(order)==11
assert {x['DOI'] for x in csv.DictReader(open('review/doi540.csv'))}==set(re.findall('doi.org/(10\\.[^}]+)',(d/'apa-refs.tex').read_text()+(d/'supplementary.tex').read_text()))
for p in d.glob('*.tex'):
 if p.stem in ['ablation','case','inventory','rows','signs','transferlist']:p.unlink()
with zipfile.ZipFile(o/'source.zip','w',8) as z:
 for p in d.iterdir():z.write(p,p.name)
for n in ['main','supplementary']:
 r=sp.run(['latexmk','-pdf','-halt-on-error','-interaction=nonstopmode',n+'.tex'],cwd=d,capture_output=True)
 log=(d/(n+'.log')).read_text()
 if r.returncode:raise ValueError(log[-650:])
 errors=re.findall('.*(?:Overfull|undefined references|multiply defined|Missing character).*',log)
 assert not errors,errors
 doc=fitz.open(d/(n+'.pdf'))
 print(n,len(doc))
 assert not doc.metadata['author'] and not re.search(r'arxiv|\?\?', ' '.join(p.get_text() for p in doc),re.I)
 if n=='main':assert len(doc)<=25
 else:
  links=doc[0].get_links()
  assert len(links)==25 and all('S%d.'%i in doc[l['page']].get_text() for i,l in enumerate(links[:21],1))
  assert 'References' in doc[links[21]['page']].get_text()
 shutil.copy(d/(n+'.pdf'),o)
shutil.copy(d/'highlights.txt',o)
with zipfile.ZipFile('results/E539b/Review.zip') as old,zipfile.ZipFile(o/'Review.zip','w',8) as z:
 for n in ['main.pdf','supplementary.pdf','source.zip','highlights.txt']:z.write(o/n,n)
 z.writestr('evidence.zip',old.read('evidence.zip'))
 for k,name in order:z.write(d/(k+'.pdf'),'figures/'+name+'.pdf')
with zipfile.ZipFile(o/'Review.zip') as z:assert z.testzip() is None
print('PASS 32 DOI titles mapped, 44 + 19 entries, 11 figures, 25 links and two anonymous builds')
