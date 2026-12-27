# RUN 309b Verify signed challenge binding to request, model, archive, actor and project. Reject real receipt swaps and malformed packet shape.
from client import *
from copy import deepcopy
from playwright.sync_api import sync_playwright
from data import panels
with running() as (c,tokens,st),sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.goto(str(c.base_url))
    identity=c.get(BASE+'/identity').json()
    a=dict(labels=[0,1,1,0],pairs=[[[1,4,3,2],[2,3,4,1]]])
    obj=dict(archive=a,dataset='A',model='v3')
    def create_job(body):
        nonce=secrets.token_hex(16)
        task,info=job(c,body,nonce)
        r=info['receipt']
        packet=st.read('p',r['id'])
        return [packet,r['id'],r,dict(job=task,nonce=nonce,pin=identity['key'],identity=identity,data=body)]
    def valid(x):
        return page.evaluate("async x=>{try{await validateReceipt(...x);replay(x[0]);return true}catch{return false}}",x)
    samples=[create_job(obj),create_job(obj),create_job(dict(obj,dataset='B')),create_job(dict(obj,model='Y')),
             create_job(dict(obj,archive=dict(a,labels=[1,1,1,0])))]
    samples.append(create_job(samples[0][0]))
    assert all(map(valid,samples))
    negatives=0
    for i,x in enumerate(samples):
        for j,y in enumerate(samples):
            if i!=j:
                assert not valid([*x[:3],y[3]])
                negatives+=1
    for field in ('project','actor'):
        q=deepcopy(samples[0])
        q[3]['identity'][field]='other'
        assert not valid(q)
        negatives+=1
    q=deepcopy(samples[-1])
    q[3]['data']['proof']['degree']=2
    assert not valid(q)
    for field in ('extra','degree','cut'):
        q=deepcopy(samples[0][0])
        if field=='extra':q['extra']=0
        if field=='degree':q['proof']['degree']=0
        if field=='cut':q['proof']['cuts'].append([1,1,1])
        assert page.evaluate("q=>{try{replay(q);return false}catch{return true}}",q)
    for m in (10,20):
        _,s,y,*_=next(panels(m))
        packet=dict(obj,archive=archive(s,y,m))
        assert valid(create_job(packet))
        fetch(c,packet,st)
    browser.close()
    print('PASS 8 valid, 30 swapped contexts, 2 identity changes, 1 proof change and 3 schema traps rejected')
