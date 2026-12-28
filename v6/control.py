# RUN 352 Matched proposal-count ablation on E348 development data. Same original anchor and one LP per target, select with exact error-aware check in both arms. Require positive paired 95% source bootstrap lower bound for each e.
from live import *
from robust import certified
from fixed import bundle
out=Path('results/E'+sys.argv[1])
anchors=bundle()
delta=defaultdict(lambda:np.zeros(4,int))
tot=np.zeros((4,2),int)
def propose(G,rhs,k):
    J=np.argsort(-rhs/np.maximum(G.sum(1),1))[:k]
    res=linprog(-np.ones(1024),A_ub=G[J],b_ub=np.maximum(0,rhs[J]),bounds=(0,1))
    assert res.success
    selected=np.zeros(1024,bool);selected[np.argsort(res.x)[:716]]=True
    return selected
with open(out/'control.csv','w') as g:
    w=csv.writer(g,lineterminator='\n')
    w.writerow(['name','e','calls_per_arm','nominal','adjusted'])
    for m in [10,20]:
        for name,s,y,d,o in panels(m):
            obj=anchors[name]['anchor'] if name in anchors else o
            S=np.zeros(1024,bool);S[obj['rows']]=True
            G,_,h=sandwich(d,y,0)
            costs=np.sort(G,axis=1)[:,::-1].cumsum(1)
            ks=range(1,obj['lo']+1)
            nominal=[S]+[propose(G,h,k) for k in ks]
            for i,e in enumerate([1,2,5,10]):
                adjusted=[S]+[propose(G,h-costs[:,e-1],k) for k in ks]
                a,b=[max(int(certified(d,y,t,e).sum()) for t in arm) for arm in (nominal,adjusted)]
                w.writerow([name,e,len(ks),a,b])
                delta[name.rsplit('_',2)[0]][i]+=b-a
                tot[i]+=[a,b]
assert len(delta)==18
ci=np.percentile(np.array(list(delta.values()))[np.random.default_rng(352).integers(18,size=(10000,18))].mean(1),[2.5,97.5],axis=0)
print('CI per source',ci.tolist())
print('PASS' if min(ci[0])>0 else 'HOLD','nominal adjusted',tot.tolist())
