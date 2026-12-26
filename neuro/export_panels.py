from policy import *
src=Path('neuro/policy.py').read_text()
expected=[r for r in csv.DictReader(open('results/E154/cases.csv')) if r['law']=='fair' and r['budget']=='5' and r['method']=='screenDP']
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
                    rows.append(T.copy())
assert len(rows)==len(expected)==140
np.savez('/tmp/ext.npz',X=bits,T=rows,opt=[int(float(a['prob'])*256) for a in expected])
