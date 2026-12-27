from urllib.request import urlopen
from pathlib import Path
import re,json,html
from concurrent.futures import ThreadPoolExecutor
def get(x):
 try:return urlopen(x,timeout=12).read().decode(errors='replace')
 except Exception as e:return str(e)
a={}
for url in ['https://proceedings.mlr.press/v267/','https://www.jmlr.org/papers/v25/','https://proceedings.neurips.cc/paper_files/paper/2024']:
 s=get(url)
 for t in ['Near-Optimal Decision Trees in a SPLIT Second','Branches: Efficiently','Optimal Decision Tree and Adaptive','Contextual Active Model Selection']:
    i=s.lower().find(t.lower())
    if i<0:continue
    a[t]=s[i-200:i+520]
Path('results/E184/links.json').write_text(json.dumps(a,indent=2)+'\n')
