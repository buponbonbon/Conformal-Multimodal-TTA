# RUN 322 Add strict-margin LP witness candidates to E320. Replay selected rows directly, require cumulative width <=2746.
from base import *
from time import perf_counter
with open('results/E320/curve.csv') as f:
    old={(r['name'],int(r['b'])):(int(r['lo']),int(r['hi'])) for r in csv.DictReader(f)}
gaps=[]
with open('results/E322/curve.csv','w') as f,open('results/E322/rows.jsonl','w') as out:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['name','b','lo','hi'])
    for name,s,y,d,obj in panels(20):
        start=perf_counter()
        G,_,h=sandwich(d,y,0)
        scale=np.maximum(1,G.sum(1))
        order=np.argsort(1-h/scale,kind='stable')
        best=np.zeros(1025,int)
        for k in range(1,21):
            budgets=[b for b in GRID if old[name,b][0]<k<=old[name,b][1]]
            if not budgets:continue
            j=order[:k]
            lp=linprog(np.ones(1024),A_ub=-G[j]/scale[j,None],b_ub=h[j]/scale[j]-1,bounds=(0,1))
            if not lp.success:continue
            idx=np.argsort(-lp.x,kind='stable')
            for b in budgets:
                if b+1<lp.fun:continue
                z=np.full(1024,-1)
                z[idx[:b]]=y[idx[:b]]
                v=int(np.count_nonzero(verdict(d,z)))
                if v>=k:
                    best[b:]=np.maximum(best[b:],v)
                    print(json.dumps([name,b,v,idx[:b].tolist()]),file=out)
                    break
        prev=0
        for b in GRID:
            l,u=old[name,b]
            l=max(l,int(best[b]))
            assert prev<=l<=u
            prev=l
            gaps.append(u-l)
            w.writerow([name,b,l,u])
        print(name,round(perf_counter()-start,3))
print('PASS' if sum(gaps)<=2746 else 'HOLD','m20 width',sum(gaps),'exact',gaps.count(0))
