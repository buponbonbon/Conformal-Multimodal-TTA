from prior import *
from pathlib import Path

topics={'A':'AUROC label budget certification model selection',
        'B':'parametric maximum feasible subsystem conflict hypergraph',
        'C':'proof logging hitting set optimality certificates',
        'D':'contrastive explanations hitting set duality'}
data=json.loads(Path('results/E249b/queries.json').read_text())
for key,items in data.items():
    print(key)
    if isinstance(items,list):
        for x in items:
            print(x.get('DOI') or x.get('doi'),x.get('title','missing'))
    else:
        print(items)
print('Screened',sum(len(v) for v in data.values() if isinstance(v,list)),'records, failed queries',sum(isinstance(v,str) for v in data.values()),'no priority claim')
