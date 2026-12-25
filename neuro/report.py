import csv,sys
from pathlib import Path
from collections import Counter
for run in sys.argv[1:]:
 p=Path('results')/('E'+run)
 rows=list(csv.DictReader((p/'cells.csv').open()))
 for tag in ['all','mlp','tree']+sorted({r['data'] for r in rows}):
    group=[r for r in rows if tag in ('all',r['rival'],r['data'])]
    solved=[r for r in group if r['size']]
    print(run,tag,dict(Counter(r['status'] for r in group)), {k:sum(int(r[k]) for r in solved) for k in ['size','union','separate_exact','disagreement','random20']},'max sec',max(float(r['seconds']) for r in group))
