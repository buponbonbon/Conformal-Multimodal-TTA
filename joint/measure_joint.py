import csv,sys,json
from pathlib import Path
from check import run
sys.path.insert(0,'claims')
from fragility import load

def samples():
    for ds,y,s in load(Path(sys.argv[1])):
        if ds!='RSNA_clean':yield ds,[y.tolist(),*s.tolist()]

if __name__=='__main__':
    with open('results/E038/budgets.csv') as f:
        prior=list(csv.DictReader(f))
    out=Path('results/E043')
    out.mkdir()
    rows=[]
    for ds,data in samples():
        for r,row in zip([1,0],run([data+[1],data+[0]]),strict=True):
            expected=[int(x['known_answer']) for x in prior if x['dataset']==ds and x['B']=='DenseNet121' and int(x['r'])==r]
            assert row['single']==expected
            del row['ids']
            row.update(dataset=ds,r=r,vs_union=1-row['upper']/row['union'],vs_pruned=1-row['upper']/row['control'],gap=(row['upper']-row['lower'])/row['upper'])
            rows.append(row)
            print(row,flush=True)
    (out/'joint.json').write_text(json.dumps(rows,indent=2)+'\n')
