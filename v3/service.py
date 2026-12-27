"""Local research API. Start with python v3/service.py /private/directory."""
import sys,secrets,hmac,os,threading,time,json,logging
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from fastapi import FastAPI,Header,Depends,HTTPException,Request,Query
from fastapi.security import HTTPBearer
from fastapi.responses import FileResponse,JSONResponse
from pydantic import BaseModel,ConfigDict,Field
import uvicorn
from storage import Store,validate,digest
from engine import solve,parse

HERE=Path(__file__).parent
BASE='/api/v3'
MAX=2*1024*1024
auth=HTTPBearer(auto_error=False)
class Submission(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
    dataset:str=Field(min_length=1,max_length=128)
    model:str=Field(min_length=1,max_length=128)
    archive:dict
    proof:dict|None=None

def unique(items):
    obj=dict(items)
    if len(obj)!=len(items):raise ValueError
    return obj

def create(store,users):
    jobs={}
    mutex=threading.Lock()
    pool=ThreadPoolExecutor(max_workers=1)
    @asynccontextmanager
    async def lifespan(app):
        yield
        pool.shutdown(wait=True)
    app=FastAPI(title='Frontier audit',version='3.0',lifespan=lifespan,docs_url=None,redoc_url=None)
    def user(header=Depends(auth)):
        if header:
            for token,principal in users.items():
                if hmac.compare_digest(token,header.credentials):return principal
        raise HTTPException(401,'Authentication required')
    @app.middleware('http')
    async def limits(request:Request,call_next):
        if request.method=='POST':
            if request.headers.get('content-type','').split(';')[0]!='application/json':
                return JSONResponse({},415)
            try:
                sizes=request.headers.getlist('content-length')
                if len(sizes)!=1 or not 0<int(sizes[0])<=MAX or 'transfer-encoding' in request.headers:
                    return JSONResponse({},413)
                body=await request.body()
                if len(body)!=int(sizes[0]):raise ValueError
                json.loads(body,object_pairs_hook=unique,parse_constant=lambda x: int(x))
            except (ValueError,RecursionError):return JSONResponse({},400)
        resp=await call_next(request)
        resp.headers['Cache-Control']='no-store'
        resp.headers['X-Content-Type-Options']='nosniff'
        resp.headers['Content-Security-Policy']="default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'"
        return resp
    @app.exception_handler(Exception)
    async def failed(request,e):
        return JSONResponse({'detail':'Integrity or storage error'},500)
    @app.get('/',include_in_schema=False)
    def index():return FileResponse(HERE/'dashboard.html')
    @app.get('/dashboard.js',include_in_schema=False)
    def js():return FileResponse(HERE/'dashboard.js')
    @app.get(BASE+'/identity')
    def identity(u=Depends(user)):
        return dict(project=u[0],actor=u[1],role=u[2],key=store.pub.public_bytes_raw().hex())
    def process(task,u,obj,nonce):
        t=time.perf_counter()
        with mutex:jobs[task]['status']='running'
        try:
            kind='import' if 'proof' in obj else 'create'
            if kind=='create':
                m=len(obj['archive']['pairs'])
                obj['proof']=solve(obj['archive'],m if m<=10 else 3,8 if m<=10 else 3)
            solved=time.perf_counter()
            receipt=store.write(u[0],u[1],obj,kind)
            binding=digest(['frontier-job-v3',nonce,task,receipt['head']])
            receipt['binding']=store.signer.sign(bytes.fromhex(binding)).hex()
            result=dict(status='done',receipt=receipt,solve_ms=(solved-t)*1000,
                        verify_store_ms=(time.perf_counter()-solved)*1000)
        except Exception:
            result=dict(status='rejected')
        with mutex:jobs[task].update(result)
    @app.post(BASE+'/jobs',status_code=202)
    def submit(payload:Submission,u=Depends(user),x_audit_nonce:str|None=Header(None,pattern='^[0-9a-f]{32}$')):
        if u[2]!='writer':raise HTTPException(403)
        obj=payload.model_dump(exclude_none=True)
        try:
            parse(obj['archive'])
            if 'proof' in payload.model_fields_set:validate(obj)
        except (ValueError,KeyError,TypeError,OverflowError,IndexError):raise HTTPException(422,'Invalid submission')
        task=secrets.token_hex(16)
        with mutex:
            if sum(j['status'] in ('running','queued') for j in jobs.values())>=8:raise HTTPException(429)
            if len(jobs)>=256:
                del jobs[next(i for i,j in jobs.items() if j['status'] in ('done','rejected'))]
            jobs[task]=dict(project=u[0],status='queued')
        pool.submit(process,task,u,obj,x_audit_nonce or task)
        return dict(job=task)
    @app.get(BASE+'/jobs/{task}')
    def status(task:str,u=Depends(user)):
        with mutex:
            if task not in jobs or jobs[task]['project']!=u[0]:raise HTTPException(404)
            return dict(jobs[task])
    @app.get(BASE+'/audits/{key}')
    def get(key:str,u=Depends(user)):
        try:return store.read(u[0],key)
        except LookupError:raise HTTPException(404)
    @app.get(BASE+'/audits/{key}/conflicts')
    def conflicts(key:str,budget:int=Query(ge=0,le=1024),u=Depends(user)):
        p=get(key,u)['proof']
        if budget>=len(p['lo']):raise HTTPException(422)
        return dict(budget=budget,lo=p['lo'][budget],hi=p['hi'][budget],
                    active=[cut for cut in p['cuts'] if cut[1]>=budget])
    @app.get(BASE+'/events')
    def events(after:int=Query(0,ge=0,le=2**63-1),limit:int=Query(20,ge=1,le=100),u=Depends(user)):
        return store.events(u[0],after,limit)
    return app

if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,mode=0o700)
    config=folder/'private.json'
    db=folder/'audit.sqlite'
    if not config.exists():
        if db.exists():raise SystemExit('Missing key material')
        with os.fdopen(os.open(config,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as f:
            json.dump(dict(key=secrets.token_hex(32),users={secrets.token_hex(32):['lab',r,r] for r in ('reader','writer')}),f)
    if config.stat().st_mode & 0o077:raise SystemExit('Require private credentials')
    cfg=json.loads(config.read_text())
    st=Store(db,bytes.fromhex(cfg['key']),os.getenv('FRONTIER_HEAD'))
    print('Public key',st.pub.public_bytes_raw().hex(),'Checkpoint',st.head,flush=True)
    uvicorn.run(create(st,cfg['users']),host='127.0.0.1',port=8083,access_log=False)
