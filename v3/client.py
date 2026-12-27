import tempfile,socket,time,threading,os,secrets
from contextlib import contextmanager
from pathlib import Path
import httpx,uvicorn
from service import create,BASE
from storage import Store,digest
from engine import archive
from auditcheck import verify

@contextmanager
def running():
    with tempfile.TemporaryDirectory() as tmp:
        store=Store(Path(tmp)/'db',os.urandom(32))
        users={secrets.token_hex(24):u for u in [('p','a','writer'),('p','b','reader'),('q','c','writer')]}
        app=create(store,users)
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            host='http://127.0.0.1:'+str(sock.getsockname()[1])
            srv=uvicorn.Server(uvicorn.Config(app,log_level='error',access_log=False))
            thread=threading.Thread(target=srv.run,kwargs={'sockets':[sock]},daemon=True)
            thread.start()
            for _ in range(500):
                if srv.started:break
                time.sleep(.01)
            assert srv.started
            try:
                with httpx.Client(base_url=host,timeout=60,trust_env=False) as c:
                    tokens=list(users)
                    c.headers['Authorization']='Bearer '+tokens[0]
                    yield c,tokens,store
            finally:
                srv.should_exit=True
                thread.join(10)

def job(c,obj,nonce=None):
    r=c.post(BASE+'/jobs',json=obj,headers={'X-Audit-Nonce':nonce} if nonce else {})
    assert r.status_code==202,r.status_code
    task=r.json()['job']
    for _ in range(3000):
        res=c.get(BASE+'/jobs/'+task).json()
        if res['status']=='done':return task,res
        assert res['status']!='rejected'
        time.sleep(.01)
    raise TimeoutError

def fetch(c,obj,store):
    start=time.perf_counter()
    nonce=secrets.token_hex(16)
    task,info=job(c,obj,nonce)
    t=time.perf_counter()
    receipt=info['receipt']
    store.pub.verify(bytes.fromhex(receipt['signature']),bytes.fromhex(receipt['head']))
    assert digest([receipt['previous'],*receipt['event']])==receipt['head']
    binding=digest(['frontier-job-v3',nonce,task,receipt['head']])
    store.pub.verify(bytes.fromhex(receipt['binding']),bytes.fromhex(binding))
    assert receipt['event'][1]=='p' and receipt['event'][3]=='a'
    assert receipt['event'][5]==('import' if 'proof' in obj else 'create')
    key=receipt['id']
    packet=c.get(BASE+'/audits/'+key).json()
    r=time.perf_counter()
    assert receipt['event'][2]==digest(packet)==key and all(packet[k]==v for k,v in obj.items())
    verify(packet['archive'],packet['proof'])
    end=time.perf_counter()
    return task,key,packet,[info['solve_ms'],info['verify_store_ms'],1000*(r-t),1000*(end-r),1000*(end-start)]
