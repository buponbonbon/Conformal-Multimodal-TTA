# RUN 338 All 284 E317/E321 packets through API, encrypted backup, pinned recovery, paginated replay, no missing event or mismatched object.
from mutations import real
from vault import Store,digest
from api import create
from fastapi.testclient import TestClient
from tempfile import TemporaryDirectory
from pathlib import Path
import time,secrets
with TemporaryDirectory() as temp:
    key=secrets.token_bytes(32)
    token=secrets.token_hex(32)
    db=Store(Path(temp)/'original',key)
    headers={'Authorization':'Bearer '+token}
    base='/api/v5'
    ids=[]
    t=time.perf_counter()
    with TestClient(create(db,token),headers=headers) as client:
        for p in real():
            response=client.post(base+'/exclusions',json=p)
            assert response.status_code==201 and response.json()['id']==digest(p)
            ids.append(digest(p))
    assert len(ids)==284
    snap=Path(temp)/'copy'
    pin=db.backup(snap)
    assert pin==response.json()['head']
    restore=Store(snap,key,pin)
    events=[]
    with TestClient(create(restore,token),headers=headers) as client:
        while True:
            page=client.get(base+'/events',params={'after':len(events)}).json()
            if not page:break
            assert len(page)<=100 and page[0]['seq']==len(events)+1
            events+=page
        assert [e['id'] for e in events]==ids and [e['seq'] for e in events]==list(range(1,285))
        for k,p in zip(ids,real()):
            assert client.get(base+'/exclusions/'+k).json()==p
    print('PASS events',len(events),'distinct',len(set(ids)),'backup bytes',snap.stat().st_size,'total seconds',round(time.perf_counter()-t,2))
