# RUN 371 Validate all E369 witnesses independently, allow one extra review error and double either cost. Report every ablation.
from portfolio7 import *
from rescan import bounds
scan=compile_oracle()
base={(r['panel'],int(r['errors']),int(r['budget'])):r for r in csv.DictReader(open('results/E369/curve.csv'))}
plans={(name,e,b):ids for name,e,b,ids in map(json.loads,open('results/E369/plans.jsonl'))}
tot=defaultdict(lambda:np.zeros(6,int))
def count(l,h):return int(np.sum((l>0)|(h<=0)))
with open('results/E371/sensitivity.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('panel e budget joint uncertain buy2 pure_buy2 review2 pure_review2'.split())
    for name,d,y,O,c in instances():
        for e in ERRORS:
            for B,X in zip(run(scan,d,y,O,c*(2-O),e),run(scan,d,y,O,c*(1+O),e)):
                b=B[0];key=name,e,b
                row=base.pop(key);ids=plans.pop(key)
                assert len(ids)==len(set(ids)) and c[ids].sum()==int(row['spent'])<=b
                state=O.copy();state[ids]+=1
                v=count(*bounds(d,y,state,e));a=count(*bounds(d,y,state,e,True))
                assert a<=v==int(row['joint'])
                vals=[v,a,B[3][0],B[4][0],X[3][0],X[4][0]]
                tot[e]+=vals;w.writerow([*key,*vals])
assert not base and not plans
for e in ERRORS:print(e,tot[e].tolist())
print('PASS independently replayed 756 plans, sensitivity reported')
