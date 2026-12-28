# RUN 348 Re-select rows for e=1,2,5,10 at budget 716. Paired development comparison. Accept per error level only with >=10% aggregate gain, no regression and exact rescan.
from live import *
from fixed import bundle
from robust import certified
out=Path('results/E'+sys.argv[1])
anchors=bundle()
base=np.zeros(4,int);new=base.copy()
with open(out/'rows.jsonl','w') as f,open(out/'paired.csv','w') as g:
    w=csv.writer(g,lineterminator='\n')
    w.writerow(['name','errors','baseline','selected'])
    for m in [10,20]:
        for name,s,y,d,orig in panels(m):
            obj=anchors[name]['anchor'] if name in anchors else orig
            S=np.zeros(len(y),bool);S[obj['rows']]=True
            G,_,h=sandwich(d,y,0)
            scale=np.maximum(G.sum(1),1)
            ranked=np.sort(G,axis=1)[:,::-1].cumsum(1)
            previous=S
            for col,e in enumerate([1,2,5,10]):
                def score(z):return int(certified(d,y,z,e).sum())
                initial=score(S)
                best=initial;chosen=S
                if score(previous)>best:best=score(previous);chosen=previous
                allowance=h-ranked[:,e-1]
                groups=[np.argsort(-allowance/scale),np.argsort(-h/scale)]
                tried=set()
                for order in groups:
                    for k in range(obj['lo'],best,-1):
                        if k<=best:break
                        J=sorted(order[:k])
                        if tuple(J) in tried:continue
                        tried.add(tuple(J))
                        rhs=allowance[J]
                        if min(rhs)<0:continue
                        A=G[J]
                        res=linprog(-np.ones(1024),A_ub=A,b_ub=rhs,bounds=(0,1))
                        if not res.success:continue
                        ids=np.argsort(res.x)[:716]
                        candidate=np.zeros(1024,bool);candidate[ids]=True
                        a=score(candidate)
                        if a>best:best=a;chosen=candidate
                assert chosen.sum()<=716 and initial<=best<=obj['lo'] and best==score(chosen)
                if best>initial:print(json.dumps([name,e,best,np.flatnonzero(chosen).tolist()]),file=f)
                base[col]+=initial;new[col]+=best
                w.writerow([name,e,initial,best]);previous=chosen
        print(m,base.tolist(),new.tolist())
assert base.tolist()==[508,425,329,244]
print('PASS' if np.all(new*10>=11*base) else 'HOLD','retained',new.tolist(),'from',base.tolist())
