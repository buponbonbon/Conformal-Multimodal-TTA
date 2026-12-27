# RUN 299 Real loopback OpenAPI and both 1024-row sizes, job, re-import, conflict projection and independent receipt verification.
# RUN 300 Anonymous, read-only and cross-project permissions. Reject invalid JSON, oversized body, schema and false proof.
# RUN 301 Cursor pagination over 25 events, signed receipts, no row data in event list and replay from SQLite.
from client import *
from data import panels,sys
from copy import deepcopy
k=int(sys.argv[1])
with running() as (c,tokens,st):
    for m in [10,20]:
        name,s,y,d,obj=next(panels(m))
        body=dict(dataset='E244',model='ensembles',archive=archive(s,y,m))
        task,key,packet,times=fetch(c,body,st)
        if k==299:
            schema=c.get('/openapi.json').json()
            assert schema['info']['version']=='3.0'
            assert fetch(c,packet,st)[1]==key
            r=c.get(BASE+'/audits/'+key+'/conflicts?budget=716').json()
            assert r['active']==[x for x in packet['proof']['cuts'] if x[1]>=716]
            print('m',m,'b716',r['lo'],r['hi'],'elapsed',round(times[-1],2))
        if k==300:
            def as_user(index):
                return {'Authorization':'Bearer '+tokens[index]}
            assert c.get(BASE+'/events',headers={'Authorization':''}).status_code==401
            assert c.post(BASE+'/jobs',json=body,headers=as_user(1)).status_code==403
            assert c.get(BASE+'/audits/'+key,headers=as_user(1)).status_code==200
            assert c.get(BASE+'/audits/'+key,headers=as_user(2)).status_code==404
            assert c.get(BASE+'/jobs/'+task,headers=as_user(2)).status_code==404
            assert c.get(BASE+'/events',headers=as_user(2)).json()==[]
            assert c.post(BASE+'/jobs',content='{"a":1,"a":2}',headers={'Content-Type':'application/json'}).status_code==400
            assert c.post(BASE+'/jobs',content=b' '*2100000,headers={'Content-Type':'application/json'}).status_code==413
            for q in (dict(body,project='q'),dict(body,proof=None),dict(body,archive={})):
                assert c.post(BASE+'/jobs',json=q).status_code==422
            bad=deepcopy(packet)
            bad['proof']['hi'][-1]=0
            assert c.post(BASE+'/jobs',json=bad).status_code==422
    if k==301:
        for j in range(23):
            job(c,dict(dataset='small',model=str(j),archive=dict(labels=[0,1],pairs=[[[1,2],[2,1]]])))
        cursor=0
        while True:
            items=c.get(BASE+'/events',params=dict(after=cursor,limit=7)).json()
            if not items:break
            assert 1<=len(items)<=7
            for item in items:
                assert item['seq']==cursor+1 and set(item)=={'seq','id','actor','time_us','kind','head'}
                cursor+=1
        assert cursor==25 and st.inspect(st.head)==st.head
    print({299:'PASS 1024x10 and 1024x20 API roundtrips',300:'PASS role and project isolation and invalid submissions at both sizes',301:'PASS 25 events cursor pages and verified store'}[k])
