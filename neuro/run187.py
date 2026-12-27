from modern import modern
from policy import *
from scipy.stats import rankdata
from orbits import plan
from math import prod
weighted=[r for r in csv.DictReader(open('results/E154/cases.csv')) if r['law']=='score' and r['budget']=='5' and r['method']=='screenDP']
f=open(out/'check.csv','w')
w=csv.writer(f,lineterminator='\n')
w.writerow(['panel','law','opt','ao','split','lickety','asr'])
src=Path('neuro/policy.py').read_text()
expected=[r for r in csv.DictReader(open('results/E154/cases.csv')) if r['law']=='fair' and r['budget']=='5' and r['method']=='screenDP']
asr={law:[float(t['prob']) for t in csv.DictReader(open('results/E154/cases.csv')) if t['law']==law and t['budget']=='5' and t['method']=='ASR'] for law in ['fair','score']}
rows=[]
for seed in range(15301,15307):
    exec(src[src.index('def tables'):src.index('header=')].replace('seed=13001',f'seed={seed}'))
    for name,scores,Z,y,orders in tables(False):
        for i in [1,2]:
            if min(scores[0].max(),scores[i].max())<.5:continue
            for r,T in zip(caps,truth(scores[0],scores[i],Z,caps)):
                if T.any() and not T.all():
                    a=expected[len(rows)]
                    assert list(a.values())[:4]==list(map(str,[seed,name,i,r]))
                    B,A=scores[0],scores[i]
                    h=[int(np.where(Z[0]!=Z[1<<j])[0][0]) for j in range(N)]
                    d=2*(rankdata(B)-rankdata(A))
                    for law,q,ref in [('fair',np.full(len(B),2),a),('score',np.rint(2*(A+B)).clip(1,3).astype(int),weighted[len(rows)])]:
                        v=modern(T,q[h],5)
                        assert v[0]==float(ref['prob']) and v[-1]==asr[law][len(rows)] and max(v)==v[0]
                        w.writerow([len(rows),law,ref['prob'],*v]);f.flush()
                    rows.append(None)
assert len(rows)==140
