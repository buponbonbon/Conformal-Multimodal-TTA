# RUN 399 Four-prefix exchange, exact agreement and reserve-bound slack with concurrent metadata check.
from common10 import *
import json,urllib.request as u,concurrent.futures as cf
sys.path.insert(0,'v9')
from improve9lib import solve
def search(q):
    try:
        j=json.load(u.urlopen('https://api.crossref.org/works?rows=4&query.bibliographic='+q,timeout=13))
        return [(a.get('title'),a.get('DOI')) for a in j['message']['items']]
    except Exception as err:return str(err)
pool=cf.ThreadPoolExecutor(4)
jobs={q:pool.submit(search,q) for q in ['adaptive%20stochastic%20boolean%20function%20evaluation','optimal%20decision%20tree%20noisy%20outcomes','AUC%20label%20noise%20bounds','robust%20optimization%20budgeted%20uncertainty']}
rows=[];cells=loose=0
for i,d,y,o,c,F in panels():
    O=int(o@bits);Y=int(y@bits)
    groups=2*o+y
    fees=Z@(groups+1)
    for e in (1,2):
        for r in (0,1):
            G=good(F,feasible(O,Y,e,r),Y)
            bs=list(range(sum(c)+1))
            mask=solve(d,y,o,c,e,r,bs)[0]
            for b,m in zip(bs,mask):
                exact=G[Z@c<=b].any(0)
                assert np.all(exact<=m)
                loose+=int((m!=exact).sum());cells+=4
            for j in range(4):
                w=(1 if F[Y,j]>0 else -1)*d[j]*(2*y-1)
                valid=np.ones(256,bool)
                for k in range(4):
                    a=np.flatnonzero(groups==k)
                    a=a[np.argsort(-w[a],kind='stable')]
                    valid&=(np.diff(Z[:,a],axis=1)<=0).all(1)
                best=fees[G[:,j]].min(initial=999)
                assert fees[G[:,j]&valid].min(initial=999)==best
                rows.append([i,e,r,j,int(F[Y,j]>0),valid.sum(),best if best<999 else -1])
save('exchange','trial e r pair pass candidates cost',rows)
Path('results/E'+sys.argv[1]+'/screen.json').write_text(json.dumps({q:f.result() for q,f in jobs.items()},indent=2))
print('PASS',len(rows),'single verdict optima, relaxed false positives',loose,'of',cells)
