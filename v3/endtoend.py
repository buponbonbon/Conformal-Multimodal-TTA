# RUN 304b Repeat entire 72 job matrix on signed challenge API after E309b. Same protocol.
# RUN 304 Full loopback 72 panel jobs including transfer, store, signature, read, independent replay. Report ms.
from client import *
from data import panels,csv,np
times=[]
with running() as (c,tokens,store),open('results/E'+__import__('sys').argv[1]+'/timing.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('panel solve_ms verify_store_ms read_ms client_check_ms total_ms'.split())
    for m in (10,20):
        for name,s,y,d,obj in panels(m):
            task,key,p,t=fetch(c,dict(dataset=name,model='E244',archive=archive(s,y,m)),store)
            assert p['proof']['lo'][716]<=obj['hi'] and p['proof']['hi'][716]>=obj['lo']
            times.append(t)
            w.writerow([name,*t])
            f.flush()
    assert len(times)==72 and len(store.events('p',0,100))==72
    print('median and p95 by phase',np.percentile(times,[50,95],axis=0).round(2).tolist())
    print('PASS 72 jobs all verified. End to end p50 %.2f ms p95 %.2f ms'%tuple(np.percentile(np.array(times)[:,-1],[50,95])))
