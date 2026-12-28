"""Local single-project planning audit. No network-facing deployment."""
from store7 import Store
from pathlib import Path
from fastapi import FastAPI,Request,HTTPException,Depends
from fastapi.responses import FileResponse
import os,secrets,json
HERE=Path(__file__).parent
def unique(items):
    obj=dict(items)
    if len(obj)!=len(items):raise ValueError
    return obj
def create(db,token):
    if len(token)<32:raise ValueError('missing local credential')
    app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
    def auth(request:Request):
        if not secrets.compare_digest(request.headers.get('Authorization','').encode(),('Bearer '+token).encode()):
            raise HTTPException(401)
    @app.middleware('http')
    async def headers(request,call_next):
        response=await call_next(request)
        response.headers.update({'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Content-Security-Policy':"default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'"})
        return response
    @app.get('/example')
    def example():return FileResponse(HERE.parent/'results/E368/example.json')
    @app.get('/')
    def home():return FileResponse(HERE/'index.html')
    @app.get("/style.css")
    def css():return FileResponse(HERE/"style.css")
    @app.get('/{script}.js')
    def js(script:str):
        if script not in ('check','ui'):raise HTTPException(404)
        return FileResponse(HERE/(script+'.js'))
    @app.post('/api/v7/plans',dependencies=[Depends(auth)],status_code=201)
    async def save(request:Request):
        buf=bytearray()
        async for chunk in request.stream():
            if len(buf)+len(chunk)>131072:raise HTTPException(413)
            buf.extend(chunk)
        try:
            p=json.loads(buf,object_pairs_hook=unique)
            return db.write('local','owner',p)
        except (ValueError,RecursionError):raise HTTPException(422,'invalid evidence')
    @app.get('/api/v7/plans/{key}',dependencies=[Depends(auth)])
    def fetch(key:str):
        try:return db.read('local',key)
        except LookupError:raise HTTPException(404)
    @app.get('/api/v7/events',dependencies=[Depends(auth)])
    def events(after:int=0):
        if not 0<=after<2**63:raise HTTPException(422)
        return db.events('local',after,100)
    return app
if __name__=='__main__':
    import uvicorn,sys
    path=Path(sys.argv[1])
    pin=os.environ.get('AUDIT_PIN')
    if path.exists() and not pin:raise SystemExit('Supply external AUDIT_PIN on restart')
    db=Store(path,bytes.fromhex(os.environ['AUDIT_KEY']),pin)
    uvicorn.run(create(db,os.environ['AUDIT_TOKEN']),host='127.0.0.1',port=8737,access_log=False)
