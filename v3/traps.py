# RUN 293 Seed 293, tied scores, reversed/identical pairs, one class and small dimensions. Compare complete oracle.
# RUN 294 Seed 294, proof structure, impossible rows, bad mask, false exclusion at full budget, claims, mismatched archives.
# RUN 295 Seed 295, signed metadata binding, certificate substitution and rehashed semantic forgeries.
from data import *
from engine import solve
from auditcheck import verify
from storage import *
from copy import deepcopy
import tempfile
sys.path.insert(0,'v2')
from E249 import panels as synthetic,oracle
k=int(sys.argv[1])
good=bad=0
with tempfile.TemporaryDirectory() as tmp:
    store=Store(tmp+'/demo.db',os.urandom(32))
    for i,a in enumerate(synthetic(k,30,7,4)):
        if k==293:
            a['pairs'][2]=a['pairs'][0][::-1]
            a['pairs'][3]=[[1]*7,[1]*7]
            if i%3!=2:a['labels']=[i%3]*7
        p=solve(a,3,2)
        assert verify(a,p)
        good+=1
        if k==293:
            costs=oracle(a)
            for b in range(8):
                exact=max(c.bit_count() for c,t in enumerate(costs) if t<=b)
                assert p['lo'][b]<=exact<=p['hi'][b]
            continue
        def reject(fn):
            global bad
            try:fn()
            except (ValueError,InvalidSignature,InvalidTag,LookupError):
                bad+=1
            else:raise AssertionError('unexpected acceptance')
        if k==294:
            for field in p:
                reject(lambda:verify(a,dict(p,**{field:None})))
            for q in [dict(p,rows=[[7]]+p['rows'][1:]),dict(p,rows=[[2,2]]+p['rows'][1:]),
                      dict(p,cuts=[[16,0]]),dict(p,cuts=[[1,7]]),dict(p,cuts=[[0,0]]),
                      dict(p,cuts=[[1,0,[-1]]]),dict(p,lo=[5]*8),dict(p,hi=[0]*8),
                      dict(p,metadata='extra'),dict(p,version=3.0)]:
                reject(lambda:verify(a,q))
            reject(lambda:verify(dict(a,labels=[False]*7),p))
            reject(lambda:verify(dict(a,pairs=[[[0]*7]*2]*4),dict(p,lo=[0]*8)))
        else:
            obj=dict(archive=a,proof=p,dataset='demo',model='m1')
            r=store.write('lab','tester',obj)
            assert store.read('lab',r['id'])==obj
            for field in ('archive','dataset','model','proof'):
                q=deepcopy(obj)
                if field=='archive':q[field]['labels'][0]^=1
                elif field=='proof':q[field]['hi'][-1]=0
                else:q[field]+='-other'
                meta=r['event'].copy()
                meta[2]=digest(q)
                reject(lambda:store.pub.verify(bytes.fromhex(r['signature']),bytes.fromhex(digest([r['previous'],*meta]))))
                if field=='proof':reject(lambda:store.write('lab','tester',q))
            reject(lambda:store.read('other',r['id']))
print('PASS valid',good,'negative cases rejected',bad,'false accepts 0')
