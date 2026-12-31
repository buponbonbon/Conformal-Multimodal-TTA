# RUN 492 Verify ordering formulas, replay every numeric summary using stdlib integer counters.
from controls22 import orders
import numpy as np,math,csv,sys
from collections import Counter
rng=np.random.default_rng(492)
for i in range(40):
    S=rng.random((20,32)) if i else np.full((20,32),.5)
    o=np.array([1]*17+[0]*15)
    c=rng.integers(1,6,len(o))
    runs={(k,s):list(a) for k,s,a in orders(S,o,c)}
    assert len(runs)==9 and all(sorted(v)==list(range(17,32)) for v in runs.values())
    H=lambda p:-p*math.log(p)-(1-p)*math.log(1-p)
    mi={j:H(sum(S[:,j])/20)-sum(map(H,S[:,j]))/20 for j in range(17,32)}
    for k in ('BALD','perprice'):
        assert runs[k,2201]==sorted(mi,key=lambda j:-mi[j]/(c[j] if k=='perprice' else 1))
    used=list(range(17))
    for j in runs['Core',2201]:
        assert j==max([t for t in mi if t not in used],key=lambda t:min(math.dist(S[:,t],S[:,u]) for u in used))
        used.append(j)
    for seed in [2201,2202,2203]:
        badge=runs['BADGE',seed]
        feature={}
        for j in mi:
            p=sum(S[:,j])/20
            v=S[:,j]*(p-int(p>=.5))
            feature[j]=np.r_[v,-v]
        assert badge[0]==max(mi,key=lambda t:np.linalg.norm(feature[t]))
        gen=np.random.default_rng(seed)
        for u,j in enumerate(badge[1:],1):
            options=[t for t in mi if t not in badge[:u]]
            w=[min(math.dist(feature[t],feature[q])**2 for q in badge[:u]) for t in options]
            assert j==(options[0] if sum(w)==0 else options[np.searchsorted(np.cumsum(w),gen.random()*sum(w))])
        e=np.random.default_rng(seed).exponential(size=15)
        assert runs['Entropy',seed]==sorted(mi,key=lambda j:e[j-17]/H(sum(S[:,j])/20))
rows=list(csv.DictReader(open('results/E490b/controls.csv')))
for r in csv.DictReader(open('results/E491/summary.csv')):
    a=[x for x in rows if x['method']==r['method'] and x['seed']==r['seed']]
    v=[int(x['bp'])-int(x[r['mode']]) for x in a]
    g=Counter()
    for x,b in zip(a,v):g[x['source']]+=b
    for values,p in [(v,''),(g.values(),'t')]:
        assert [sum(a>0 for a in values),sum(a==0 for a in values),sum(a<0 for a in values)]==[int(r[p+k]) for k in 'wtl']
    assert min(v)==int(r['worst']) and sum(v)==int(r['net'])
print('PASS 360 order checks and all 18 integer comparisons')
