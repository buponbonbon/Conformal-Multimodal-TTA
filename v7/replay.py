# RUN 379 Clean Git export. Replay exact, both controls, sensitivity, browser, price example and PDF using hash-checked E244 cache.
from pathlib import Path
import subprocess as sp,tempfile,shutil
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    snap=sp.check_output(['git','archive','HEAD','v7','v6','v5','v4','v3','budgetlab','eswa-paper',*['results/E'+i for i in ['244','245','314','316b']]])
    sp.run(['tar','xf','-'],input=snap,cwd=root,check=True)
    for i,s,files in [('368','small',['example.json']),('369','benchmark',['curve.csv','plans.jsonl']),('370','benchmark',['curve.csv']),('371','sensitivity',['sensitivity.csv']),('374b','differential',[]),('375','testapp',[]),('376','example',['grid.json']),('377','figures',[]),('378','paperbuild',[])]:
        name=Path('results/E'+i)
        (root/name).mkdir()
        print(i,flush=True)
        log=sp.check_output(['python','v7/'+s+'.py',i],cwd=root)
        assert log==(name/'log.txt').read_bytes(),i
        for f in files:assert (root/name/f).read_bytes()==(name/f).read_bytes(),f
    def extract(f):return sp.check_output(['pdftotext',str(f),'-'])
    assert extract(root/name/'main.pdf')==extract(name/'main.pdf')
    print('PASS nine Git-export replays, identical tables, logs and manuscript text. Cached scores.')
